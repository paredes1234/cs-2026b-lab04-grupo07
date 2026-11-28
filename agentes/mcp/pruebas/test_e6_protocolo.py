"""E6 (Lab 11): análisis del protocolo y costo de contexto del catálogo (sin LLM ni red)."""
import asyncio, json, pathlib, sys

from mcp import Client

MCP = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(MCP / "servidor_mcp"), str(MCP / "cliente")]
import sancamilo_mcp as srv                                    # noqa: E402
import traza_mcp                                               # noqa: E402

TRAZAS = MCP / "trazas"
PRESUPUESTO_TOKENS = 560        # catálogo optimizado (535); el original medía 647


def herramientas():
    async def _run():
        async with Client(srv.mcp) as c:
            return (await c.list_tools()).tools
    return asyncio.run(_run())


def test_el_catalogo_cabe_en_el_presupuesto_de_contexto():
    cat = [{"name": t.name, "description": t.description, "inputSchema": t.input_schema} for t in herramientas()]
    assert traza_mcp.tokens(json.dumps(cat, ensure_ascii=False)) <= PRESUPUESTO_TOKENS


def test_las_descripciones_no_arrastran_la_sangria_del_docstring():
    assert all("\n" not in t.description for t in herramientas())


def test_las_descripciones_siguen_dando_los_valores_validos():
    d = {t.name: t.description for t in herramientas()}
    assert all(m in d["reglas_mercado"] for m in ("SAN_CAMILO", "ALTIPLANO", "RIO_SECO"))
    assert "RECOJO o DELIVERY" in d["validar_pedido"] and "0-23" in d["validar_pedido"]
    assert "PROD-1 o PROD-2" in d["consultar_stock"] and d["registrar_pedido_borrador"].startswith("ESCRIBE")


def test_metricas_de_la_traza_e4():
    m = traza_mcp.metricas(traza_mcp.cargar(TRAZAS / "e4_pedido_rio_seco"))
    assert m["mensajes"] == 14 and m["errores_de_protocolo"] == 0
    assert m["errores_de_negocio"] == ["reglas_mercado"]        # el error provocado llega como isError
    assert list(m["latencia_ms"])[:2] == ["server/discover", "tools/list"]   # sin initialize (2026-07-28)
    assert m["catalogo_tokens_total"] == 647


def test_la_optimizacion_se_mide_con_la_misma_herramienta():
    antes = traza_mcp.metricas(traza_mcp.cargar(TRAZAS / "e4_pedido_rio_seco"))["catalogo_tokens_total"]
    despues = traza_mcp.metricas(traza_mcp.cargar(TRAZAS / "e6_catalogo_optimizado"))["catalogo_tokens_total"]
    assert despues < antes and round(100 * (antes - despues) / antes) == 17


def test_diagrama_de_secuencia_generado_desde_la_traza():
    mmd = traza_mcp.a_mermaid(traza_mcp.cargar(TRAZAS / "e4_pedido_rio_seco"))
    assert mmd.startswith("sequenceDiagram") and "A->>S: server/discover" in mmd
    assert "isError: true, mercado desconocido" in mmd
    assert mmd.index("A->>U: ¿Aprueba la escritura?") < mmd.index("tools/call registrar_pedido_borrador")
