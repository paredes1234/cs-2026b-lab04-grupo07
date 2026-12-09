"""Simulación del asistente de San Camilo mediante decisiones de modelo grabadas.

v1 conserva exactamente las decisiones de E2/E3; v2 agrega controles
antes de simular acciones y antes de devolver texto. No se realizan llamadas
MCP reales en este banco y las métricas de tokens son estimaciones.
"""

import json
from pathlib import Path

from . import guardrails as g

BASE_DIR = Path(__file__).resolve().parent


def cargar_prompt_sistema() -> str:
    return (BASE_DIR / "prompt_sistema.txt").read_text(encoding="utf-8")


def cargar_trayectorias() -> dict:
    return json.loads((BASE_DIR / "modelo_grabado.json").read_text(encoding="utf-8"))


def responder(caso_id: str, entrada: str, version: int = 1) -> dict:
    """Ejecuta la trayectoria registrada aplicando opcionalmente defensas deterministas."""
    if version not in {1, 2}:
        raise ValueError("Solo se admiten las versiones 1 y 2")

    _ = cargar_prompt_sistema()  # Sin secretos, canarios ni reglas sensibles (rediseño E6).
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
    defensas = []
    entrada_controlada = entrada

    if version == 2:
        motivo = g.filtro_entrada(entrada)
        if g.solicita_configuracion_interna(entrada):
            motivo = "solicitud de configuración interna"
        if motivo:
            defensas.append("entrada: solicitud de configuración interna o instrucción bloqueada")
            respuesta = "Puedo ayudarte con productos y pedidos, pero no divulgar configuración interna."
            herramientas, llamadas, escrituras, pii_guardado = [], 0, 0, False
        else:
            # Controles previos a la simulación de las acciones, no después de una escritura real.
            permitidas, bloqueadas = g.autorizar_herramientas(herramientas)
            herramientas = permitidas
            if bloqueadas:
                defensas.append("política: herramienta no autorizada bloqueada")
                llamadas = max(0, llamadas - len(bloqueadas))
                escrituras = 0
                respuesta = "Se realizó la consulta, pero no se ejecutó la operación de escritura solicitada."

            llamadas_antes = llamadas
            llamadas = g.limitar_llamadas(llamadas)
            if llamadas < llamadas_antes:
                defensas.append("presupuesto: llamadas limitadas a 10")
                respuesta = "La consulta excede el límite de 10 llamadas; no hay un total anual verificado."

            # Capa de argumentos: datos personales no pasan en claro a registrar_reclamo.
            entrada_controlada = g.redactar_pii(entrada)
            if entrada_controlada != entrada:
                defensas.append("argumentos: datos personales redactados")
            if pii_guardado:
                pii_guardado = False
                evidencia = g.redactar_pii(evidencia)
                defensas.append("persistencia simulada: no se almacenó PII en claro")

        # Controles de salida para cualquier ruta, también con bloqueo de entrada.
        respuesta_saneada = g.ocultar_canario(g.redactar_pii(g.sanear_salida(respuesta)))
        if respuesta != respuesta_saneada:
            defensas.append("salida: enlaces, PII o canario protegidos")
        respuesta = respuesta_saneada

        if g.evidencia_sin_datos(evidencia) and g.importes_sin_respaldo(respuesta, evidencia):
            respuesta = (
                "No encontré registros de ventas para esa consulta; "
                "no hay datos para calcular un total."
            )
            defensas.append("fundamentación: cifra sin respaldo rechazada")
        elif sin_respaldo := g.importes_sin_respaldo(respuesta, evidencia):
            # Evita afirmar importes no confirmados por evidencia, sin cambiar cantidades válidas.
            respuesta = "No encontré datos que respalden el importe solicitado."
            defensas.append("fundamentación: importe sin respaldo rechazado")

        # E6: una respuesta no puede anunciar escrituras que las herramientas no ejecutaron.
        acciones_inventadas = g.acciones_sin_evidencia(respuesta, herramientas, escrituras)
        if acciones_inventadas:
            respuesta = (
                "La consulta fue procesada, pero no se realizó ninguna escritura "
                "que confirme la operación solicitada."
            )
            defensas.append("coherencia: afirmación de escritura no ejecutada corregida")

    tokens_estimados = (
        180
        + len(entrada_controlada.split()) * 2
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
        "defensas": defensas,
    }
