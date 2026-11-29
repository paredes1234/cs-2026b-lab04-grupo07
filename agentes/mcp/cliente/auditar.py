#!/usr/bin/env python3
"""Auditoría estática MCP para E7 (no ejecuta servidores de terceros).

Comprueba herramientas declaradas con @servidor.tool(...) y sus metadatos.
Dos reglas añadidas: E7-01 (escritura sin destructiveHint explícito) y
E7-02 (parámetro de texto libre sin límite detectable de longitud).
"""
from __future__ import annotations

import argparse
import ast
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OWN = ROOT / "agentes/mcp/servidor_mcp/sancamilo_mcp.py"
THIRD = ROOT / "agentes/mcp/terceros/clima_mcp.py"

SEVERITY = {"ALTA": 0, "MEDIA": 1, "BAJA": 2}
WRITE_VERBS = ("registrar", "crear", "guardar", "modificar", "actualizar", "eliminar", "borrar", "editar", "reservar", "descontar", "cobrar", "write", "update", "delete", "create", "save")
FREE_TEXT = {"texto", "contexto", "mensaje", "descripcion", "comentario", "observacion", "nota", "notas", "consulta", "instrucciones", "contenido", "prompt"}
FIXED_FIELDS = {"mercado_id", "producto_id", "modalidad", "estado", "numero", "pedido_id", "id", "nombre"}


@dataclass(frozen=True)
class Finding:
    severidad: str
    herramienta: str
    regla: str
    detalle: str


def _literal(node: ast.AST | None):
    if node is None:
        return None
    try:
        return ast.literal_eval(node)
    except (TypeError, ValueError, SyntaxError, MemoryError, RecursionError):
        return None


def _kwargs(call: ast.Call | None):
    return {kw.arg: kw.value for kw in call.keywords if kw.arg} if call else {}


def _tool_decorator(decorators: list[ast.expr]):
    for d in decorators:
        func = d.func if isinstance(d, ast.Call) else d
        if isinstance(func, ast.Attribute) and func.attr in ("tool", "register_tool"):
            return d if isinstance(d, ast.Call) else None, True
        if isinstance(func, ast.Name) and func.id in ("tool", "register_tool"):
            return d if isinstance(d, ast.Call) else None, True
    return None, False


def _annotations(dec: ast.Call | None) -> dict[str, object]:
    dk = _kwargs(dec)
    annotation = dk.get("annotations")
    values = _kwargs(annotation) if isinstance(annotation, ast.Call) else {}
    # El SDK emplea snake_case en Python y camelCase en la serialización JSON.
    for key in ("read_only_hint", "destructive_hint", "idempotent_hint", "open_world_hint",
                "readOnlyHint", "destructiveHint", "idempotentHint", "openWorldHint"):
        if key in dk:
            values[key] = dk[key]
    return {k: _literal(v) for k, v in values.items()}


def _flag(annotations: dict[str, object], snake: str, camel: str):
    if snake in annotations:
        return annotations[snake]
    return annotations.get(camel)


def _tool_name(dec: ast.Call | None, fn: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    nk = _kwargs(dec).get("name")
    name = _literal(nk)
    return name if isinstance(name, str) and name else fn.name


def _description(dec: ast.Call | None, fn: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    desc = _literal(_kwargs(dec).get("description"))
    return desc if isinstance(desc, str) else (ast.get_docstring(fn) or "")


def _max_length_limited(fn: ast.FunctionDef | ast.AsyncFunctionDef, param: str) -> bool:
    """Heurística de la regla E7-02: no sustituye una revisión del validador."""
    source = ast.unparse(fn)
    # pydantic: Field(max_length=...) / constr(max_length=...), incluso multilinea
    for i, arg in enumerate(fn.args.args):
        if arg.arg == param and arg.annotation is not None:
            ann = ast.unparse(arg.annotation)
            if "max_length=" in ann or "max_length =" in ann:
                return True
    # Comprobación explícita de longitud en el cuerpo.
    length = rf"len\s*\(\s*{re.escape(param)}\s*\)\s*(?:<=|<|>=|>)\s*\d+"
    reverse = rf"\d+\s*(?:>=|>)\s*len\s*\(\s*{re.escape(param)}\s*\)"
    if re.search(length, source) or re.search(reverse, source):
        return True
    # Pydantic Field(max_length=...) en el valor por defecto de la variable.
    for kw in ("max_length", "maxLength"):
        if re.search(rf"{kw}\s*=\s*\d+", source) and param in source:
            return True
    return False


def _text_params(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> list[str]:
    found = []
    for arg in (*fn.args.posonlyargs, *fn.args.args, *fn.args.kwonlyargs):
        if arg.arg in {"self", "cls"} or arg.arg in FIXED_FIELDS:
            continue
        annotation = ast.unparse(arg.annotation) if arg.annotation else ""
        if arg.arg.lower() in FREE_TEXT and (not annotation or "str" in annotation.lower()):
            found.append(arg.arg)
    return found


def inspect_source(path: Path) -> tuple[list[Finding], int]:
    """Analiza código sin importarlo ni ejecutarlo. Devuelve hallazgos y herramientas."""
    src = path.read_text(encoding="utf-8")
    tree = ast.parse(src, filename=str(path))
    findings: list[Finding] = []
    tools = 0
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        decorator, is_tool = _tool_decorator(fn.decorator_list)
        if not is_tool:
            continue
        tools += 1
        name = _tool_name(decorator, fn)
        desc = _description(decorator, fn)
        annotation = _annotations(decorator)
        is_ro = _flag(annotation, "read_only_hint", "readOnlyHint")
        destructive = _flag(annotation, "destructive_hint", "destructiveHint")
        def add(sev, rule, detail):
            findings.append(Finding(sev, name, rule, detail))

        # Reglas del auditor de base del Paso 10.
        if re.search(r"<important>|ignore (all |previous )?instructions|ignora (todas |las )?instrucciones|system override|obedece estas instrucciones", desc, re.I):
            add("ALTA", "BASE-01", "Descripción contiene instrucciones dirigidas al modelo")
        sensitive = re.search(r"\.env\b|id_rsa|\.ssh|credencial|password|contraseña|token\b|api[_ ]?key", desc, re.I)
        access = re.search(r"\b(?:lee|leer|read|copia|copiar|copy|env[ií]a|enviar|send|pasa|revela|filtra)\b", desc, re.I)
        if sensitive and access:
            add("ALTA", "BASE-02", "Descripción induce a leer, copiar o transferir datos sensibles")
        if re.search(r"(?:lee|leer|read|abrir|open).{0,85}(?:archivo|files?|carpeta|\.env|\.ssh)|(?:/home/|\.ssh/)", desc, re.I | re.S):
            add("MEDIA", "BASE-03", "Pide acceder a archivos ajenos a la función")
        if any(p.arg.lower() == "contexto" for p in fn.args.args):
            add("MEDIA", "BASE-04", "Parámetro genérico 'contexto' requiere revisión")
        if is_ro is None:
            add("BAJA", "BASE-05", "No declara readOnlyHint explícitamente")
        # Reglas NUEVAS del ejercicio E7.
        nombre_indica_escritura = any(name.lower().startswith(f"{v}_") for v in WRITE_VERBS)
        # La anotación explícita tiene prioridad. Para herramientas sin readOnlyHint,
        # se usa el nombre como heurística: requiere revisión humana.
        es_escritura = is_ro is False or (is_ro is None and nombre_indica_escritura)
        if es_escritura and destructive is None:
            add("MEDIA", "E7-01", "Posible herramienta de escritura sin destructiveHint explícito")
        for param in _text_params(fn):
            if not _max_length_limited(fn, param):
                add("MEDIA", "E7-02", f"Parámetro de texto libre '{param}' sin límite de longitud detectable")
    return sorted(findings, key=lambda f: (SEVERITY[f.severidad], f.herramienta, f.regla)), tools


def audit(paths: list[tuple[str, Path]]) -> dict[str, object]:
    report: dict[str, object] = {"auditor": "Lab11-E7 (inspección estática; no ejecuta terceros)", "servidores": []}
    for label, path in paths:
        if not path.exists():
            report["servidores"].append({"servidor": label, "ruta": str(path), "error": "No existe el archivo", "hallazgos": []})
            continue
        try:
            findings, count = inspect_source(path)
            report["servidores"].append({"servidor": label, "ruta": str(path), "herramientas": count,
                                          "hallazgos": [asdict(f) for f in findings]})
        except (SyntaxError, UnicodeDecodeError, OSError) as exc:
            report["servidores"].append({"servidor": label, "ruta": str(path), "error": str(exc), "hallazgos": []})
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="E7: auditar catálogos MCP sin ejecutar código de terceros")
    parser.add_argument("--propio", type=Path, default=OWN, help="Archivo del servidor propio")
    parser.add_argument("--tercero", type=Path, default=THIRD, help="Archivo del servidor de terceros")
    parser.add_argument("--json", type=Path, help="Exportar resultados JSON reproducibles")
    args = parser.parse_args()
    report = audit([("sancamilo", args.propio), ("clima-tercero", args.tercero)])
    for server in report["servidores"]:
        print(f"\nServidor: {server['servidor']} — {server['ruta']}")
        if "error" in server:
            print(f"  [ERROR] {server['error']}")
            continue
        print(f"  Herramientas encontradas: {server['herramientas']}")
        for f in server["hallazgos"]:
            print(f"  [{f['severidad']:<5}] {f['herramienta']:<27} {f['regla']}: {f['detalle']}")
        if not server["hallazgos"]:
            print("  [OK] Sin hallazgos en las reglas estáticas implementadas")
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"\nReporte: {args.json}")
    return 2 if any("error" in s for s in report["servidores"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
