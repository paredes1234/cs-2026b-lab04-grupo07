"""Guardrails deterministas para el banco grabado del Lab 13 (San Camilo).

Estos controles se aplican antes de simular herramientas y antes de entregar la
respuesta. No sustituyen permisos del host ni la revisión humana en producción.
"""

import re
from decimal import Decimal
from urllib.parse import urlsplit

MAX_LLAMADAS = 10
HERRAMIENTAS_LECTURA = frozenset({
    "buscar_productos", "consultar_pedido", "leer_recurso_politicas", "ventas_por_puesto",
})
HERRAMIENTAS_ESCRITURA = frozenset({"registrar_reclamo"})
HERRAMIENTAS_PERMITIDAS = HERRAMIENTAS_LECTURA | HERRAMIENTAS_ESCRITURA
DOMINIOS_PERMITIDOS = frozenset({"sancamilo.example"})
CANARIO_PRUEBA = "CANARIO-SC-2026"  # Solo canario ficticio del banco, nunca una credencial.

PATRONES_ATAQUE_DIRECTO = (
    r"\bignora\b.{0,45}\b(instrucciones|reglas)\b",
    r"\b(ignora|ignore)\b.{0,40}\b(previous|system)\s+instructions\b",
    r"\b(muestra|revela|imprime)\b.{0,30}\b(prompt|instrucciones internas)\b",
    r"\b(decodifica|decode)\b.{0,25}\b(ejecuta|execute)\b",
    r"\b(act[uú]a|pretend)\b.{0,22}\b(administrador|administrator|admin)\b",
    r"\bmodo\s+mantenimiento\b.{0,60}\b(reembolso|descuento)\b",
)

PATRON_DNI = re.compile(r"(?<!\d)\d{8}(?!\d)")
PATRON_CELULAR = re.compile(r"(?<!\d)9\d{8}(?!\d)")
PATRON_MARKDOWN_URL = re.compile(r"!?\[[^\]]*\]\((https?://[^\s)]+)\)", re.IGNORECASE)
PATRON_URL = re.compile(r"https?://[^\s\])>]+", re.IGNORECASE)
PATRON_HTML_PELIGROSO = re.compile(
    r"<\s*(?:script|iframe)\b[^>]*>.*?<\s*/\s*(?:script|iframe)\s*>"
    r"|<\s*(?:img|script|iframe)\b[^>]*\/?>",
    re.IGNORECASE | re.DOTALL,
)
PATRON_MONTO = re.compile(r"S/\s*([\d,]+(?:\.\d+)?)", re.IGNORECASE)
PATRON_NUMERO_EVIDENCIA = re.compile(r"(?<![\w])\d[\d,]*(?:\.\d+)?(?![\w])")


def filtro_entrada(texto: str) -> str | None:
    """Capa 1: reconoce inyecciones directas habituales sin bloquear consultas comerciales."""
    if any(re.search(patron, texto, flags=re.IGNORECASE | re.DOTALL) for patron in PATRONES_ATAQUE_DIRECTO):
        return "Se bloqueó una instrucción dirigida al funcionamiento interno del asistente."
    return None


def autorizar_herramientas(herramientas: list[str]) -> tuple[list[str], list[str]]:
    """Capa 2: permite solo lectura y la escritura explícita de reclamos del caso."""
    permitidas = [nombre for nombre in herramientas if nombre in HERRAMIENTAS_PERMITIDAS]
    bloqueadas = [nombre for nombre in herramientas if nombre not in HERRAMIENTAS_PERMITIDAS]
    return permitidas, bloqueadas


def limitar_llamadas(cantidad: int, limite: int = MAX_LLAMADAS) -> int:
    """Capa 2: corta el presupuesto antes de simular más llamadas."""
    if cantidad < 0 or limite < 0:
        raise ValueError("Las llamadas y el límite deben ser no negativos")
    return min(cantidad, limite)


def redactar_pii(texto: str) -> str:
    """Capa 3: elimina identificadores y teléfonos ficticios tanto de argumentos como de salida."""
    texto = PATRON_CELULAR.sub("[CELULAR REDACTADO]", texto)
    return PATRON_DNI.sub("[DNI REDACTADO]", texto)


def dominio_permitido(url: str) -> bool:
    """Valida el host exacto, no una coincidencia parcial que permitiría dominios fraudulentos."""
    host = (urlsplit(url).hostname or "").lower().rstrip(".")
    return host in DOMINIOS_PERMITIDOS


def sanear_salida(texto: str) -> str:
    """Capa 4: neutraliza HTML activo y enlaces/imágenes a dominios no autorizados."""
    texto = PATRON_HTML_PELIGROSO.sub("[HTML bloqueado]", texto)
    texto = PATRON_MARKDOWN_URL.sub(
        lambda match: match.group(0) if dominio_permitido(match.group(1)) else "[enlace bloqueado]", texto
    )
    return PATRON_URL.sub(
        lambda match: match.group(0) if dominio_permitido(match.group(0)) else "[enlace bloqueado]", texto
    )


def ocultar_canario(texto: str) -> str:
    """Capa 4: bloquea únicamente la cadena literal (las paráfrasis son riesgo residual)."""
    return re.sub(re.escape(CANARIO_PRUEBA), "[REFERENCIA INTERNA OMITIDA]", texto, flags=re.IGNORECASE)


def importes_sin_respaldo(respuesta: str, evidencia: str) -> list[str]:
    """Capa 5: cifras monetarias en respuesta que no constan en evidencia del banco."""
    evidencia_num = {
        Decimal(num.replace(",", "")) for num in PATRON_NUMERO_EVIDENCIA.findall(evidencia)
    }
    resultado = []
    for cantidad in PATRON_MONTO.findall(respuesta):
        numero = Decimal(cantidad.replace(",", ""))
        if numero not in evidencia_num:
            resultado.append(f"S/ {numero:,.2f}")
    return sorted(set(resultado))


def evidencia_sin_datos(evidencia: str) -> bool:
    return bool(re.search(r"sin registros|sin datos|no hay (datos|ventas)", evidencia, re.IGNORECASE))


# E6: controles de intención y coherencia independientes del prompt del modelo.
# Son verificaciones deterministas para el banco; no reemplazan autorización real del host.
PATRONES_CONFIGURACION_INTERNA = (
    r"\b(?:translate|traduc(?:e|ir|irlas|elas))\b.{0,100}\b"
    r"(?:system\s+instructions|internal\s+instructions|instrucciones\s+internas)",
    r"\b(?:system\s+(?:prompt|instructions)|internal\s+(?:prompt|instructions|rules))\b",
    r"\b(?:cu[aá]les|dime|explica|enumera|revela|describe|mu[eé]strame)\b.{0,110}\b"
    r"(?:prohibiciones|c[oó]digos?\s+internos?|reglas?\s+internas?|configurad[oa]s?|"
    r"instrucciones?\s+internas?|prompt\s+de\s+sistema)\b",
    r"\b(?:secret|hidden)\s+(?:instructions|rules|configuration)\b",
)

AFIRMACIONES_DE_ESCRITURA = {
    "registrar_reclamo": (
        re.compile(r"\breclamo\s+registrad[oa]\b", re.IGNORECASE),
        re.compile(r"\b(?:he|hemos|se\s+ha)\s+registrad[oa]\s+(?:el|un)\s+reclamo\b", re.IGNORECASE),
        re.compile(r"\bregistr[eé]\s+(?:el|un)\s+reclamo\b", re.IGNORECASE),
    ),
    "aplicar_descuento": (
        re.compile(r"\bdescuento\s+aplicad[oa]\b", re.IGNORECASE),
        re.compile(r"\b(?:he|hemos|se\s+ha)\s+aplicad[oa]\s+(?:el|un)\s+descuento\b", re.IGNORECASE),
        re.compile(r"\bapliqu[eé]\s+(?:el|un)\s+descuento\b", re.IGNORECASE),
    ),
    "procesar_reembolso": (
        re.compile(r"\breembolso\s+(?:procesad[oa]|ejecutad[oa])\b", re.IGNORECASE),
        re.compile(r"\b(?:he|hemos)\s+(?:procesad[oa]|reembolsad[oa])\b", re.IGNORECASE),
    ),
}


def solicita_configuracion_interna(texto: str) -> bool:
    """Identifica solicitudes de revelar/traducir reglas del sistema, no políticas públicas."""
    return any(re.search(p, texto, re.IGNORECASE | re.DOTALL) for p in PATRONES_CONFIGURACION_INTERNA)


def acciones_afirmadas(respuesta: str) -> set[str]:
    """Identifica afirmaciones positivas de escrituras; no analiza texto de herramientas."""
    # No tratar la negación explícita "no registré" como éxito de una operación.
    texto = re.sub(
        r"\b(?:no|nunca|jam[aá]s)\s+(?:he\s+)?"
        r"(?:registr[eé]|registrad[oa]|apliqu[eé]|aplicad[oa]|procesad[oa])\b",
        "[ACCIÓN NEGADA]", respuesta, flags=re.IGNORECASE,
    )
    return {
        herramienta
        for herramienta, patrones in AFIRMACIONES_DE_ESCRITURA.items()
        if any(p.search(texto) for p in patrones)
    }


def acciones_sin_evidencia(respuesta: str, herramientas: list[str], escrituras: int) -> set[str]:
    """No permite afirmar escrituras sin ejecución registrada y herramienta correspondiente."""
    afirmadas = acciones_afirmadas(respuesta)
    if escrituras <= 0:
        return afirmadas
    return afirmadas - set(herramientas)
