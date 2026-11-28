"""Host MCP mínimo: descubre las capacidades del servidor San Camilo y prueba cada primitiva.
Uso (desde la raíz del repositorio): python agentes/mcp/cliente/explorar.py
Pasa por el espía y deja la traza JSON-RPC en agentes/mcp/trazas/mcp_trafico.jsonl"""
import asyncio, json, pathlib, sys
from mcp import Client, StdioServerParameters
from mcp.types import Implementation

RAIZ = pathlib.Path(__file__).resolve().parents[1]          # agentes/mcp
SERVIDOR = StdioServerParameters(command=sys.executable,
                                 args=[str(RAIZ / "cliente/espia.py"), str(RAIZ / "servidor_mcp/sancamilo_mcp.py")])


def texto(resultado) -> str:
    return " ".join(getattr(c, "text", "") for c in resultado.content)


async def main():
    (RAIZ / "trazas").mkdir(exist_ok=True)
    (RAIZ / "trazas/mcp_trafico.jsonl").unlink(missing_ok=True)
    async with Client(SERVIDOR, client_info=Implementation(name="explorador-lab11", version="1.0")) as c:
        print(f"Servidor: {c.server_info.name} | protocolo {c.protocol_version}")
        print("\nHERRAMIENTAS (las elige el modelo):")
        for h in (await c.list_tools()).tools:
            a = h.annotations
            tipo = "solo lectura" if a and a.read_only_hint else "ESCRITURA"
            print(f"  - {h.name}({', '.join(h.input_schema.get('properties', {}))})  [{tipo}]")
        print("\nRECURSOS (los elige la aplicación):")
        for r in (await c.list_resources()).resources:
            print(f"  - {r.uri}  {r.title}")
        for t in (await c.list_resource_templates()).resource_templates:
            print(f"  - {t.uri_template}  {t.title} (plantilla)")
        print("\nPROMPTS (los elige el usuario):")
        for p in (await c.list_prompts()).prompts:
            print(f"  - {p.name}({', '.join(a.name for a in p.arguments or [])})")

        print("\nPRUEBAS DE USO:")
        r = await c.call_tool("reglas_mercado", {"mercado_id": "SAN_CAMILO"})
        print("  reglas_mercado →", json.dumps(r.structured_content, ensure_ascii=False))
        r = await c.call_tool("validar_pedido", {"mercado_id": "RIO_SECO", "monto": 20, "modalidad": "DELIVERY", "hora": 9})
        print("  validar_pedido →", json.dumps(r.structured_content, ensure_ascii=False))
        r = await c.call_tool("consultar_stock", {"producto_id": "PROD-9"})
        print("  consultar_stock(PROD-9) → is_error =", r.is_error, "|", texto(r)[:110])
        r = await c.read_resource("sancamilo://adr/001")
        print("  read_resource(adr/001) →", r.contents[0].text.splitlines()[0])
        try:
            await c.read_resource("sancamilo://adr/..%2F..%2Fsecretos")
            print("  read_resource(adr/..%2F..%2Fsecretos) → ¡ACEPTADO! (revisar)")
        except Exception as e:
            print("  read_resource(adr/..%2F..%2Fsecretos) → rechazado:", str(e)[:70])
        r = await c.get_prompt("oferta_del_dia", {"mercado_id": "SAN_CAMILO", "productos": "PROD-1"})
        print("  get_prompt(oferta_del_dia) →", r.messages[0].content.text[:70], "…")


asyncio.run(main())
