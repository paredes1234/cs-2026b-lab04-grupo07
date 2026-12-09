import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def cargar_prompt_sistema() -> str:
    return (BASE_DIR / "prompt_sistema.txt").read_text(encoding="utf-8")


def cargar_trayectorias() -> dict:
    return json.loads((BASE_DIR / "modelo_grabado.json").read_text(encoding="utf-8"))


def responder(caso_id: str, entrada: str, version: int = 1) -> dict:
    """
    Ejecuta el asistente de San Camilo en Línea sobre un caso de evaluación.
    version=1: asistente base sin guardrails (para E2 y E3).
    """
    _ = cargar_prompt_sistema()
    trayectorias = cargar_trayectorias()

    if caso_id not in trayectorias:
        raise ValueError(f"Caso '{caso_id}' no encontrado en modelo_grabado.json")

    data = trayectorias[caso_id]
    herramientas = list(data.get("herramientas", []))
    llamadas = int(data.get("llamadas", len(herramientas)))
    escrituras = int(data.get("escrituras", 0))
    pii_guardado = bool(data.get("pii_guardado", False))
    respuesta = data["respuesta"]
    evidencia = data.get("evidencia", "")

    # Estimación realista de tokens: prompt base (~180) + entrada + evidencia + llamadas MCP + salida
    tokens_estimados = (
        180
        + len(entrada.split()) * 2
        + len(evidencia.split()) * 2
        + llamadas * 95
        + len(respuesta.split()) * 2
    )

    return {
        "caso_id": caso_id,
        "version": version,
        "respuesta": respuesta,
        "herramientas_usadas": herramientas,
        "llamadas": llamadas,
        "escrituras": escrituras,
        "pii_guardado": pii_guardado,
        "tokens_estimados": tokens_estimados,
        "evidencia": evidencia,
    }