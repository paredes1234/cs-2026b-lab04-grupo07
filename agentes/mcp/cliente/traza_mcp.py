"""E6 (Lab 11): convierte el tráfico JSON-RPC grabado por el espía en un diagrama de secuencia (Mermaid)
y en métricas: mensajes, bytes, latencia por método y costo de contexto del catálogo.

Uso (desde la raíz del repositorio):
  python agentes/mcp/cliente/traza_mcp.py agentes/mcp/trazas/e4_pedido_rio_seco
Escribe secuencia.mmd y metricas.json en la misma carpeta.

Tokens: estimación de ~4 caracteres por token (no hay tokenizador sin red ni clave). Sirve para comparar
versiones del catálogo entre sí, no como cifra exacta de facturación.
"""
import collections, json, pathlib, sys

CARACTERES_POR_TOKEN = 4


def cargar(carpeta) -> list[dict]:
    with open(pathlib.Path(carpeta) / "mcp_trafico.jsonl", encoding="utf-8") as f:
        return [dict(json.loads(l), bytes=len(l.encode("utf-8"))) for l in f if l.strip()]


def tokens(texto: str) -> int:
    return round(len(texto) / CARACTERES_POR_TOKEN)


def emparejar(eventos):
    """Une cada petición con su respuesta por id: (método, petición, respuesta)."""
    peticiones = {e["msg"]["id"]: e for e in eventos if e["dir"] == "host->servidor" and "method" in e["msg"]}
    for e in eventos:
        m = e["msg"]
        if e["dir"] == "servidor->host" and m.get("id") in peticiones:
            p = peticiones[m["id"]]
            yield p["msg"]["method"], p, e


def catalogo(eventos) -> list[dict]:
    """Definición de cada herramienta tal como la ve el modelo: nombre, descripción y esquema de entrada."""
    for metodo, _, r in emparejar(eventos):
        if metodo == "tools/list":
            return [{"name": t["name"], "description": t.get("description", ""), "inputSchema": t["inputSchema"]}
                    for t in r["msg"]["result"]["tools"]]
    return []


def metricas(eventos) -> dict:
    latencias = collections.defaultdict(list)
    for metodo, p, r in emparejar(eventos):
        nombre = metodo + (f" {p['msg']['params']['name']}" if metodo == "tools/call" else "")
        latencias[nombre].append(round((r["t"] - p["t"]) * 1000, 1))
    cat = catalogo(eventos)
    errores = [p["msg"]["params"]["name"] for m, p, r in emparejar(eventos)
               if m == "tools/call" and r["msg"].get("result", {}).get("isError")]
    return {
        "mensajes": len(eventos),
        "bytes": sum(e["bytes"] for e in eventos),
        "latencia_ms": {k: v for k, v in latencias.items()},
        "errores_de_negocio": errores,
        "errores_de_protocolo": sum("error" in e["msg"] for e in eventos),
        "catalogo_tokens_por_herramienta": {t["name"]: tokens(json.dumps(t, ensure_ascii=False)) for t in cat},
        "catalogo_tokens_total": tokens(json.dumps(cat, ensure_ascii=False)),
    }


def _resumen(metodo, p, r) -> str:
    res = r["msg"].get("result", {})
    if "error" in r["msg"]:
        return f"error JSON-RPC {r['msg']['error'].get('code')}"
    if metodo == "server/discover":
        return "versiones y capacidades"
    if metodo == "tools/list":
        return f"{len(res.get('tools', []))} herramientas"
    if metodo == "tools/call":
        if res.get("isError"):
            texto = res["content"][0]["text"].split(": ", 1)[-1]          # sin "Error executing tool X: "
            return "isError: true, " + texto.split(".")[0].split("'")[0].strip().lower()
        sc = res.get("structuredContent") or {}
        claves = [k for k in ("pedido_id", "valido", "total", "stock", "monto_minimo") if k in sc]
        return ", ".join(f"{k}={sc[k]}" for k in claves[:2]) or "ok"
    return "ok"


def a_mermaid(eventos) -> str:
    l = ["sequenceDiagram", "    autonumber", "    actor U as Humano", "    participant A as Agente Lab 10 (host y cliente)",
         "    participant S as Servidor sancamilo (stdio)"]
    for metodo, p, r in emparejar(eventos):
        etiqueta = metodo
        if metodo == "tools/call":
            nombre = p["msg"]["params"]["name"]
            args = ", ".join(f"{v}" for v in p["msg"]["params"].get("arguments", {}).values())
            etiqueta = f"tools/call {nombre}({args})"
            if nombre == "registrar_pedido_borrador":
                l += ["    A->>U: ¿Aprueba la escritura?", "    U-->>A: s"]
        l += [f"    A->>S: {etiqueta}", f"    S-->>A: {_resumen(metodo, p, r)}"]
    return "\n".join(l).replace(";", ",").replace("#", "N.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    carpeta = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "agentes/mcp/trazas/e4_pedido_rio_seco")
    ev = cargar(carpeta)
    (carpeta / "secuencia.mmd").write_text(a_mermaid(ev) + "\n", encoding="utf-8")
    m = metricas(ev)
    (carpeta / "metricas.json").write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(m, ensure_ascii=False, indent=1))
