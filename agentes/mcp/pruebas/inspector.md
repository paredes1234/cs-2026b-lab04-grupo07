# Evidencias de MCP Inspector (Lab 11, E3)

Comando (desde la raíz del repositorio):

```
npx @modelcontextprotocol/inspector python agentes/mcp/servidor_mcp/sancamilo_mcp.py
```

## Captura 1 — Catálogo
![Catálogo en MCP Inspector](capturas/01-catalogo.png)

**Comentario:** En *Tools → List Tools* aparecen 4 herramientas en orden estable: `reglas_mercado`, `validar_pedido`, `consultar_stock` y `registrar_pedido_borrador`. Cada descripción indica qué hace, el formato de los parámetros y los valores válidos sin leer el código. Las tres primeras muestran `readOnlyHint: true`; `registrar_pedido_borrador` muestra `readOnlyHint: false`, `destructiveHint: false`, `idempotentHint: false` y `openWorldHint: false`, es decir, la única escritura y solo crea. En *Resources* se ven `sancamilo://mercados` y `sancamilo://estados-puesto`, la plantilla `sancamilo://adr/{numero}` y, en *Prompts*, `oferta_del_dia` y `revisar_cambio`.

## Captura 2 — Llamada correcta
![Llamada correcta](capturas/02-llamada-correcta.png)

**Comentario:** `validar_pedido` con `mercado_id=RIO_SECO`, `monto=20`, `modalidad=DELIVERY`, `hora=9`. Devuelve `isError: false` y `structuredContent` con `valido: true`, `costo_envio: 7.0` y `total: 27.0`, coherentes con `mercados.json` (delivery S/ 7, mínimo S/ 15, horario 6-15 h). La salida tipada puede validarse contra el `outputSchema` sin interpretar texto.

## Captura 3 — Llamada con error
![Llamada con error](capturas/03-llamada-con-error.png)

**Comentario:** `consultar_stock` con `producto_id=PROD-9` devuelve `isError: true` y el mensaje «Producto desconocido 'PROD-9'. Valores válidos: PROD-1, PROD-2». Es un error de negocio (`ToolError`) visible para el modelo, no un error de protocolo JSON-RPC: el agente puede leerlo y reintentar con un valor válido. Prueba adicional recomendada: leer `sancamilo://adr/..%2F..%2Fsecretos` y comprobar que el recurso se rechaza.
