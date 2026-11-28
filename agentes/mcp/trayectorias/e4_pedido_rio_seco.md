# E4. El agente del Lab 10 usando el servidor MCP

## Qué cambió en el agente

Nada en el núcleo. `agentes/agente/nucleo.py`, `contrato.py` y `modelos.py` siguen iguales.

- `agentes/mcp/agente/herramientas_mcp.py` (Adapter, Lab 07) ofrece la misma interfaz que `Herramientas` del Lab 10, `catalogo()` y una función por herramienta, pero descubre las herramientas con `tools/list`. Agrega `leer_recurso(uri)` porque el host decide exponer los recursos.
- `agentes/agente/politica.py` suma `requieren_aprobacion`. El host la llena con `herramientas_de_escritura()`, que lee `readOnlyHint=false` de las anotaciones. Sin aprobador, la escritura se bloquea.
- `agentes/agente/humano.py` muestra la herramienta y sus argumentos cuando la escritura viene de MCP.
- `agentes/mcp/agente/ejecutar_mcp.py` conecta todo a través de `cliente/espia.py`, que graba el JSON-RPC.

## Consulta de negocio

> Quiero 3 unidades de PROD-1 del mercado Río Seco con delivery, para las 10 de la mañana. El producto me sale S/ 24. ¿Se puede? Si se puede, déjame el pedido registrado como borrador y dime el total.

Necesita 3 herramientas de lectura (`reglas_mercado`, `consultar_stock`, `validar_pedido`) y la escritura `registrar_pedido_borrador`.

## Trayectoria

Las decisiones las tomó el asistente de IA (Claude Code) una por una, viendo la observación real del paso anterior (`ejecutar_mcp.py --grabado --parcial`, equivalente a `ModeloInteractivo`). Quedaron en `e4_pedido_rio_seco.json`. La corrida final las reproduce con `ModeloGrabado` y las herramientas se ejecutan de verdad por MCP.

| Paso | Pensamiento (resumen) | Acción vía MCP | Observación real |
|---|---|---|---|
| 1 | Pedir las reglas con el nombre que dio el cliente | `reglas_mercado("Río Seco")` | ERROR: mercado desconocido, valores válidos ALTIPLANO, RIO_SECO, SAN_CAMILO |
| 2 | Corregir con el identificador válido | `reglas_mercado("RIO_SECO")` | mínimo S/ 15, delivery S/ 7, horario 6 a 15 |
| 3 | Revisar stock antes de validar | `consultar_stock("PROD-1")` | stock 10, disponible |
| 4 | Validar sin guardar | `validar_pedido("RIO_SECO", 24, "DELIVERY", 10)` | válido, envío 7.0, total 31.0 |
| 5 | Registrar (pide aprobación) | `registrar_pedido_borrador(...)` | aprobado por el humano, BORRADOR-001, total 31.0 |
| 6 | Responder | final | total S/ 31 y borrador BORRADOR-001 |

## Error corregido por el agente

El error del paso 1 fue provocado, como permite la guía. Usamos el texto del cliente, `Río Seco`, en lugar del identificador. El servidor respondió con `isError: true` y la lista de valores válidos (`ToolError` en `_mercado`), y en el paso 2 el agente repitió la llamada con `RIO_SECO`. No fue un error de protocolo: la llamada JSON-RPC respondió bien y el error llegó como resultado.

## Aprobación humana

La política detuvo `registrar_pedido_borrador` y mostró la herramienta con sus argumentos. Un integrante del grupo respondió `s` en el chat, y la respuesta quedó transcrita en `trazas/e4_pedido_rio_seco/respuestas_humanas.txt` y registrada en `aprobaciones.jsonl` sin datos personales. Las 3 lecturas no pidieron aprobación.

## Evidencias

| Archivo | Contenido |
|---|---|
| `trayectorias/e4_pedido_rio_seco.json` | 6 decisiones del modelo |
| `trazas/e4_pedido_rio_seco/agente.jsonl` | eventos del agente (paso, acción, observación) |
| `trazas/e4_pedido_rio_seco/mcp_trafico.jsonl` | 14 mensajes JSON-RPC capturados por el espía |
| `trazas/e4_pedido_rio_seco/aprobaciones.jsonl` | decisión humana sobre la escritura |
| `trazas/e4_pedido_rio_seco/BORRADOR-001.json` | copia del borrador creado |
| `pruebas/test_e4_agente_mcp.py` | 7 pruebas: catálogo descubierto, escrituras por anotación, error como observación, recursos, bloqueo sin aprobador, rechazo y la trayectoria completa |

Reproducir: `python agentes/mcp/agente/ejecutar_mcp.py --grabado --respuestas agentes/mcp/trazas/e4_pedido_rio_seco/respuestas_humanas.txt`.
