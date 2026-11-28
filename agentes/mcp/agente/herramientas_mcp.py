"""E4 (Lab 11): adaptador MCP para el agente del Lab 10 (patrón Adapter del Lab 07).

Ofrece la misma interfaz que agente.herramientas.Herramientas (catalogo() y una función por herramienta),
así el núcleo ReAct, el contrato y la política del Lab 10 no cambian. Las herramientas ya no viven en el
código del agente: se descubren en tiempo de ejecución desde el servidor MCP (tools/list).

El cliente MCP es asíncrono y el agente es síncrono: la conexión vive en un bucle de eventos propio,
en un hilo aparte, y cada llamada espera su resultado.
"""
import asyncio, json, threading

from mcp import Client


class HerramientasMCP:
    def __init__(self, servidor, exponer_recursos: bool = True, client_info=None, timeout: float = 60):
        """servidor: StdioServerParameters (subproceso, por ejemplo a través del espía) o el MCPServer
        en memoria (pruebas). exponer_recursos: decisión del HOST, no del servidor."""
        self._exponer_recursos, self._timeout = exponer_recursos, timeout
        self._bucle = asyncio.new_event_loop()
        threading.Thread(target=self._bucle.run_forever, daemon=True).start()
        self._listo, self._cerrar = threading.Event(), None
        self._error = None
        self._tarea = asyncio.run_coroutine_threadsafe(self._conectar(servidor, client_info), self._bucle)
        if not self._listo.wait(timeout) or self._error:
            raise RuntimeError(f"No se pudo conectar con el servidor MCP: {self._error}")
        self._tools = {t.name: t for t in self._llamar(self._cliente.list_tools()).tools}

    async def _conectar(self, servidor, client_info):
        self._cerrar = asyncio.Event()
        try:
            async with Client(servidor, client_info=client_info) as c:
                self._cliente = c
                self._listo.set()
                await self._cerrar.wait()            # la conexión sigue abierta hasta cerrar()
        except Exception as e:                       # noqa: BLE001 (se informa en __init__)
            self._error = e
            self._listo.set()

    def _llamar(self, corrutina):
        return asyncio.run_coroutine_threadsafe(corrutina, self._bucle).result(self._timeout)

    def cerrar(self):
        if self._cerrar is not None:
            self._bucle.call_soon_threadsafe(self._cerrar.set)
            self._tarea.result(self._timeout)
        self._bucle.call_soon_threadsafe(self._bucle.stop)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.cerrar()

    # --- misma interfaz que las herramientas locales del Lab 10 ---
    def catalogo(self) -> dict:
        cat = {n: f"{t.description.strip()} Parámetros: {json.dumps(t.input_schema.get('properties', {}), ensure_ascii=False)}"
               for n, t in self._tools.items()}
        if self._exponer_recursos:                   # decisión del HOST: los recursos los controla la aplicación
            cat["leer_recurso"] = "Lee un recurso MCP por URI (por ejemplo sancamilo://mercados). Parámetros: uri"
        return cat

    def herramientas_de_escritura(self) -> set:
        """Las anotaciones son PISTAS del servidor, no garantías: úselas solo con servidores de confianza."""
        return {n for n, t in self._tools.items() if not (t.annotations and t.annotations.read_only_hint)}

    def leer_recurso(self, uri: str) -> str:
        r = self._llamar(self._cliente.read_resource(uri))
        return "\n".join(getattr(c, "text", "") for c in r.contents)

    def __getattr__(self, nombre):
        if nombre.startswith("_") or nombre not in self.__dict__.get("_tools", {}):
            raise AttributeError(nombre)

        def invocar(**args):
            r = self._llamar(self._cliente.call_tool(nombre, args))
            if r.structured_content is not None and not r.is_error:
                cuerpo = json.dumps(r.structured_content, ensure_ascii=False)
            else:
                cuerpo = " ".join(getattr(c, "text", "") for c in r.content)
            return ("ERROR: " if r.is_error else "") + cuerpo
        return invocar
