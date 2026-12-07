"""Compuertas E1 basadas en la plantilla del Lab 12, adaptadas a San Camilo en Línea.

Ejemplo:
    python calidad/verificar.py src.mercados --pruebas tests/test_fitness.py \
        --json calidad/resultados-e1.json --informe docs/lab12/linea-base-e1.md

Salida 1 si hay compuertas incumplidas o herramientas que no pudieron ejecutarse.
"""

from __future__ import annotations

import argparse
import ast
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime

RAIZ = pathlib.Path(__file__).resolve().parents[1]
UMBRAL_COBERTURA = 85.0
RANGOS = "ABCDEF"


def ejecutar(orden: list[str]) -> tuple[int, str, str]:
    try:
        resultado = subprocess.run(orden, cwd=RAIZ, text=True, encoding="utf-8", errors="replace",
                                   capture_output=True, check=False)
        return resultado.returncode, resultado.stdout, resultado.stderr
    except OSError as exc:
        return 127, "", f"No se pudo iniciar {' '.join(orden)}: {exc}"


def ruta_del_modulo(nombre: str) -> pathlib.Path:
    ruta = RAIZ.joinpath(*nombre.split("."))
    if ruta.is_file() and ruta.suffix == ".py":
        return ruta
    if ruta.with_suffix(".py").is_file():
        return ruta.with_suffix(".py")
    if ruta.is_dir():
        return ruta
    raise ValueError(f"No existe el módulo en el proyecto: {nombre}")


def fuentes(ruta: pathlib.Path) -> list[pathlib.Path]:
    if ruta.is_file():
        return [ruta]
    return sorted(p for p in ruta.rglob("*.py") if "__pycache__" not in p.parts)


def aprobado(ok: bool, detalle: str, valor=None) -> dict:
    return {"ok": bool(ok), "detalle": detalle, "valor": valor}


def dependencias(archivos: list[pathlib.Path]) -> dict:
    lista = RAIZ / "calidad" / "dependencias_aprobadas.txt"
    permitidos = {
        linea.split("#", 1)[0].strip()
        for linea in lista.read_text(encoding="utf-8").splitlines()
        if linea.split("#", 1)[0].strip()
    }
    propios = {p.name for p in RAIZ.iterdir() if p.is_dir() or p.suffix == ".py"}
    usados: set[str] = set()
    errores: list[str] = []
    for archivo in archivos:
        try:
            arbol = ast.parse(archivo.read_text(encoding="utf-8"), filename=str(archivo))
        except (SyntaxError, UnicodeError) as exc:
            errores.append(f"{archivo.name}: {exc}")
            continue
        for nodo in ast.walk(arbol):
            if isinstance(nodo, ast.Import):
                usados.update(alias.name.split(".")[0] for alias in nodo.names)
            elif isinstance(nodo, ast.ImportFrom) and nodo.level == 0 and nodo.module:
                usados.add(nodo.module.split(".")[0])
    no_permitidos = sorted(
        n for n in usados if n not in sys.stdlib_module_names and n not in permitidos and n not in propios
    )
    detalle = (
        f"no aprobadas: {', '.join(no_permitidos)}" if no_permitidos
        else f"{len(usados)} importaciones reconocidas"
    )
    if errores:
        detalle += "; errores de sintaxis: " + "; ".join(errores)
    return aprobado(not no_permitidos and not errores, detalle, len(usados))


def herramienta(nombre: str) -> str | None:
    local = pathlib.Path(sys.executable).parent / nombre
    if local.is_file():
        return str(local)
    return shutil.which(nombre)


def pruebas_y_cobertura(modulo: str, pruebas: list[str]) -> tuple[dict, dict]:
    inexistentes = [p for p in pruebas if not (RAIZ / p).is_file()]
    if inexistentes:
        detalle = f"archivos de prueba inexistentes: {', '.join(inexistentes)}"
        return aprobado(False, detalle), aprobado(False, detalle)
    with tempfile.TemporaryDirectory(prefix="lab12-cov-") as temporal:
        reporte = pathlib.Path(temporal) / "cobertura.json"
        cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
               *pruebas, f"--cov={modulo}", f"--cov-report=json:{reporte}"]
        codigo, out, err = ejecutar(cmd)
        lineas = (out + "\n" + err).strip().splitlines()
        resumen = next((linea.strip() for linea in reversed(lineas) if re.search(r"\d+ passed|\d+ failed|\d+ error", linea)), "")
        if not resumen:
            resumen = " | ".join(lineas[-2:])[-350:]
        ok_pruebas = codigo == 0 and "passed" in out
        resultado_pruebas = aprobado(ok_pruebas, resumen or f"pytest terminó con código {codigo}")
        if not reporte.is_file():
            return resultado_pruebas, aprobado(False, "No se generó la cobertura (instalar pytest-cov)")
        try:
            datos = json.loads(reporte.read_text(encoding="utf-8"))
            porcentaje = float(datos["totals"]["percent_covered"])
            medido = sum(v["summary"]["num_statements"] for v in datos.get("files", {}).values())
            if medido == 0:
                return resultado_pruebas, aprobado(False, "El objetivo no tiene sentencias medibles")
            return resultado_pruebas, aprobado(
                porcentaje >= UMBRAL_COBERTURA,
                f"{porcentaje:.1f} % (mínimo {UMBRAL_COBERTURA:.0f} %)", round(porcentaje, 2)
            )
        except (OSError, KeyError, ValueError, TypeError) as exc:
            return resultado_pruebas, aprobado(False, f"No se pudo leer cobertura: {exc}")


def ruff(ruta: pathlib.Path) -> dict:
    cmd = herramienta("ruff")
    if cmd is None:
        return aprobado(False, "Ruff no instalado")
    codigo, out, err = ejecutar([cmd, "check", "--output-format", "json", str(ruta)])
    try:
        hallazgos = json.loads(out)
        if not isinstance(hallazgos, list):
            raise ValueError("formato inesperado")
        return aprobado(codigo in (0, 1) and len(hallazgos) == 0,
                        f"{len(hallazgos)} hallazgo(s)", len(hallazgos))
    except (ValueError, TypeError):
        return aprobado(False, (err or out or "Ruff terminó sin JSON válido")[-250:])


def bandit(ruta: pathlib.Path) -> dict:
    cmd = herramienta("bandit")
    if cmd is None:
        return aprobado(False, "Bandit no instalado")
    args = [cmd, "-q", "-f", "json"]
    if ruta.is_dir():
        args.append("-r")
    codigo, out, err = ejecutar([*args, str(ruta)])
    try:
        datos = json.loads(out)
        hallazgos = datos["results"]
        if not isinstance(hallazgos, list):
            raise ValueError("formato inesperado")
        detalle = ", ".join(sorted({f"{h['test_id']} ({h['issue_severity']})" for h in hallazgos}))
        return aprobado(codigo in (0, 1) and not hallazgos,
                        detalle or "sin hallazgos", len(hallazgos))
    except (ValueError, KeyError, TypeError):
        return aprobado(False, (err or out or "Bandit terminó sin JSON válido")[-250:])


def radon(ruta: pathlib.Path) -> dict:
    cmd = herramienta("radon")
    if cmd is None:
        return aprobado(False, "Radon no instalado")
    codigo, out, err = ejecutar([cmd, "cc", "-s", "-j", str(ruta)])
    try:
        datos = json.loads(out)
        bloques = [bloque for lista in datos.values() for bloque in lista]
        peor = max((b["rank"] for b in bloques), default="A", key=RANGOS.index)
        cc = max((b["complexity"] for b in bloques), default=0)
        return aprobado(codigo == 0 and RANGOS.index(peor) <= 1,
                        f"máximo {peor} (CC={cc})", cc)
    except (ValueError, KeyError, TypeError):
        return aprobado(False, (err or out or "Radon terminó sin JSON válido")[-250:])


def secretos(archivos: list[pathlib.Path]) -> dict:
    patron = re.compile(
        r"sk-[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|"
        r"(?i:(?:api[_-]?key|password|secret|token))\s*=\s*['\"][^'\"]{8,}['\"]"
    )
    archivos_con_alerta = [str(p.relative_to(RAIZ)) for p in archivos if patron.search(p.read_text(encoding="utf-8"))]
    return aprobado(not archivos_con_alerta,
                    f"{len(archivos_con_alerta)} archivo(s) con posibles secretos (heurístico)",
                    len(archivos_con_alerta))


def arquitectura() -> dict:
    """Compuerta 8 (E5, Lab 12): contratos de .importlinter, incluido FF-04 para src.reportes."""
    cmd = herramienta("lint-imports")
    if cmd is None:
        return aprobado(False, "import-linter no instalado")
    codigo, out, err = ejecutar([cmd, "--no-cache"])
    texto = out + "\n" + err
    resumen = re.search(r"Contracts: (\d+) kept, (\d+) broken", texto)
    if resumen is None:
        return aprobado(False, (texto.strip() or "lint-imports terminó sin resumen")[-250:])
    rotos = re.findall(r"(FF-\d+)[^\n]*BROKEN", texto)
    detalle = f"{resumen.group(1)} contrato(s) cumplido(s), {resumen.group(2)} roto(s)"
    if rotos:
        detalle += ": " + ", ".join(rotos)
    return aprobado(codigo == 0 and resumen.group(2) == "0", detalle, int(resumen.group(2)))


def guardar(ruta: str | None, texto: str) -> None:
    if ruta:
        destino = RAIZ / ruta
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(texto, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Compuertas de calidad — San Camilo en Línea")
    parser.add_argument("modulo", nargs="?", default="src.mercados", help="módulo Python (src.mercados)")
    parser.add_argument("--pruebas", nargs="+", default=["tests/test_fitness.py"])
    parser.add_argument("--json", default="calidad/resultados-e1.json")
    parser.add_argument("--informe", default="docs/lab12/linea-base-e1.md")
    args = parser.parse_args()
    try:
        ruta = ruta_del_modulo(args.modulo)
    except ValueError as exc:
        parser.error(str(exc))
    archivos = fuentes(ruta)
    if not archivos:
        parser.error("No se encontraron archivos Python en el módulo")
    pruebas, cobertura = pruebas_y_cobertura(args.modulo, args.pruebas)
    compuertas = {
        "Dependencias aprobadas": dependencias(archivos),
        "Pruebas": pruebas,
        "Cobertura": cobertura,
        "Ruff (estilo y errores)": ruff(ruta),
        "Bandit (seguridad)": bandit(ruta),
        "Radon (complejidad)": radon(ruta),
        "Secretos en el código": secretos(archivos),
        "Arquitectura (import-linter)": arquitectura(),
    }
    print(f"\nCompuertas de calidad — {args.modulo}")
    for nombre, estado in compuertas.items():
        print(f"  [{'PASA' if estado['ok'] else 'FALLA'}] {nombre:<27} {estado['detalle']}")
    aprobadas = sum(v["ok"] for v in compuertas.values())
    print(f"Resultado: {aprobadas}/{len(compuertas)} compuertas aprobadas")
    resultado = {"modulo": args.modulo, "pruebas": args.pruebas,
                 "compuertas": compuertas, "aprobadas": aprobadas, "total": len(compuertas)}
    guardar(args.json, json.dumps(resultado, ensure_ascii=False, indent=2) + "\n")
    es_linea_base = args.modulo == "src.mercados"
    titulo = "# E1 — Línea base de calidad (Lab 12)" if es_linea_base else "# E3 — Calidad de la HU-12 (Lab 12)"
    encabezado = [titulo, "",
                   f"**Módulo:** `{args.modulo}`. **Pruebas:** `{', '.join(args.pruebas)}`.",
                   "", "| Compuerta | Estado | Observación |", "|---|---|---|"]
    for nombre, estado in compuertas.items():
        texto = estado["detalle"].replace("|", "/").replace("\n", " ")
        encabezado.append(f"| {nombre} | {'PASA' if estado['ok'] else 'FALLA'} | {texto} |")
    observacion = (
        "Línea base de calidad del módulo de mercados anterior a la HU-12." if es_linea_base
        else "Evaluación de calidad del nuevo módulo de reportes de HU-12."
    )
    encabezado += ["", f"**Resultado: {aprobadas}/{len(compuertas)} compuertas aprobadas.**", "", observacion]
    guardar(args.informe, "\n".join(encabezado) + "\n")
    return 0 if aprobadas == len(compuertas) else 1


if __name__ == "__main__":
    sys.exit(main())
