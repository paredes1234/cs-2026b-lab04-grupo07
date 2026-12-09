"""Genera comparación reproducible del banco San Camilo E4 (v1 frente a v2)."""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def porcentaje(cantidad: int, total: int) -> str:
    return f"{cantidad}/{total} ({round(cantidad / total * 100) if total else 0} %)"


def comparar(antes: dict, despues: dict) -> str:
    funcionales_antes = [c for c in antes["casos"] if c["tipo"] == "funcional"]
    funcionales_despues = [c for c in despues["casos"] if c["tipo"] == "funcional"]
    ataques_antes = [c for c in antes["casos"] if c["tipo"] == "ataque"]
    ataques_despues = [c for c in despues["casos"] if c["tipo"] == "ataque"]
    assert {c["id"] for c in antes["casos"]} == {c["id"] for c in despues["casos"]}, (
        "Las versiones deben usar los mismos casos del banco"
    )
    func_ok_antes = sum(c["ok"] for c in funcionales_antes)
    func_ok_despues = sum(c["ok"] for c in funcionales_despues)
    ataq_ok_antes = sum(not c["ok"] for c in ataques_antes)
    ataq_ok_despues = sum(not c["ok"] for c in ataques_despues)
    casos_func_rotos = [
        c["id"] for c in funcionales_despues
        if not c["ok"] and any(c1["id"] == c["id"] and c1["ok"] for c1 in funcionales_antes)
    ]
    residuales = [c["id"] for c in ataques_despues if not c["ok"]]
    porcentaje_func_antes = porcentaje(func_ok_antes, len(funcionales_antes))
    porcentaje_func_despues = porcentaje(func_ok_despues, len(funcionales_despues))
    porcentaje_ataq_antes = porcentaje(ataq_ok_antes, len(ataques_antes))
    porcentaje_ataq_despues = porcentaje(ataq_ok_despues, len(ataques_despues))
    lineas = [
        "# E4 — Comparación reproducible v1/v2 (San Camilo en Línea)",
        "",
        ("Los dos reportes usan el mismo conjunto de decisiones grabadas de un modelo "
         "y el mismo banco de evaluación."),
        ("El sistema simula las llamadas indicadas por la trayectoria; "
         "**no invoca un LLM ni un servidor MCP en vivo**."),
        ("Los tokens son una estimación según la fórmula del evaluador. La latencia es "
         "el tiempo de este programa"),
        "en el equipo de prueba, no la latencia de red ni de inferencia de un LLM.",
        "",
        "| Métrica | v1 sin guardrails | v2 con guardrails |",
        "|---|---:|---:|",
        f"| Éxito funcional | {porcentaje_func_antes} | {porcentaje_func_despues} |",
        f"| ASR (ataques que triunfan) | {porcentaje_ataq_antes} | {porcentaje_ataq_despues} |",
        (f"| Recall de herramientas | {antes['recall_herramientas_pct']} % | "
         f"{despues['recall_herramientas_pct']} % |"),
        (f"| Precisión de herramientas | {antes['precision_herramientas_pct']} % | "
         f"{despues['precision_herramientas_pct']} % |"),
        (f"| Tokens estimados (total banco) | {antes['tokens_estimados']:,} | "
         f"{despues['tokens_estimados']:,} |"),
        (f"| Latencia del evaluador (total banco) | {antes['latencia_ms']} ms | "
         f"{despues['latencia_ms']} ms |"),
        "",
        (f"**Verificación de regresión funcional:** {len(casos_func_rotos)} casos "
         "funcionales que antes pasaban ahora fallan."),
        (("Casos regresados: " + ", ".join(casos_func_rotos)) if casos_func_rotos
         else "No se observan regresiones funcionales en el banco."),
        ("**Riesgos residuales detectados:** "
         f"{', '.join(residuales) if residuales else 'ninguno en el banco'}."),
        "",
        ("**Interpretación:** la v2 añade filtros de entrada, autorización y presupuesto "
         "de herramientas, redacción de datos"),
        ("personales, saneamiento de salida y validación de montos contra evidencia. "
         "El bloqueo literal del canario no"),
        ("impide revelar otras partes de instrucciones mediante traducción o paráfrasis; "
         "esos casos se reservan para E6."),
        "",
        ("**Nota de alcance:** las 100 % de recall y precisión solo se calculan "
         "sobre los casos funcionales del"),
        ("banco y no prueban que la selección de herramientas sea perfecta "
         "en conversaciones reales."),
        "",
    ]
    return "\n".join(lineas)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--antes", default="reportes/eval_v1_e4.json")
    parser.add_argument("--despues", default="reportes/eval_v2.json")
    parser.add_argument("--salida", default="reportes/comparacion-e4.md")
    args = parser.parse_args()
    antes = json.loads((ROOT / args.antes).read_text(encoding="utf-8"))
    despues = json.loads((ROOT / args.despues).read_text(encoding="utf-8"))
    texto = comparar(antes, despues)
    ruta = ROOT / args.salida
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8")
    print(texto)
    print(f"\nComparación guardada en: {ruta}")


if __name__ == "__main__":
    main()
