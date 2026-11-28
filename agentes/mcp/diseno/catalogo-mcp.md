# Catálogo MCP — San Camilo en Línea (Lab 11, E1)

Servidor `sancamilo` · transporte `stdio` · protocolo MCP 2026-07-28 · archivo `agentes/mcp/servidor_mcp/sancamilo_mcp.py`.
Principio: la lógica de negocio vive en `src/` (reglas de mercado, patrón State, inventario); el servidor solo la **publica**, no la copia.

## 1. Tabla del catálogo

| Capacidad | Primitiva | ¿Escribe? | Justificación |
|---|---|---|---|
| Reglas comerciales de un mercado (mínimo, delivery, horario) | Herramienta `reglas_mercado` | No | Consulta con parámetro (`mercado_id`) que el modelo debe elegir; reutiliza `RegistroMercados` (ADR-008). |
| Validar un pedido contra las reglas del mercado | Herramienta `validar_pedido` | No | Cálculo con 4 parámetros; reutiliza `ReglasMercado.validar_pedido`. Un incumplimiento es un resultado (`valido=false`), no un fallo. |
| Stock de un producto | Herramienta `consultar_stock` | No | Consulta puntual al inventario (`InventarioRepository`); no reserva ni descuenta. |
| Registrar un pedido en estado BORRADOR | Herramienta `registrar_pedido_borrador` | **Sí, solo crea** | Única escritura: crea un archivo `BORRADOR-NNN.json` nuevo; no cobra, no reserva stock, nunca edita ni borra. |
| Reglas de todos los mercados | Recurso `sancamilo://mercados` | No | Contexto estable que decide el host, no el modelo. |
| Ciclo de vida del `PedidoPuesto` (RECIBIDO→LISTO→…) | Recurso `sancamilo://estados-puesto` | No | Se deriva probando el patrón State real; no se copia a mano. |
| Decisiones de arquitectura (ADR) | Recurso plantilla `sancamilo://adr/{numero}` | No | Contexto identificado por URI; el número se valida (`[0-9]{3}`) y se rechazan rutas (`../`). |
| Redactar la oferta del día de un mercado | Prompt `oferta_del_dia` | No | Plantilla que invoca el usuario; manda consultar reglas y stock antes de redactar. |
| Revisar un cambio de código | Prompt `revisar_cambio` | No | Plantilla del Lab 09; trata el diff como dato, no como instrucción. |

Total: 4 herramientas (1 de escritura), 3 recursos (1 plantilla), 2 prompts. Se evitó exponer más herramientas para no encarecer el contexto del catálogo (Sección 1.6 de la guía).

## 2. Descripción de cada herramienta (definida antes de programar)

### `reglas_mercado(mercado_id)` — solo lectura
- **Qué hace:** devuelve las reglas comerciales de un mercado: monto mínimo, si permite delivery, costo de delivery y horario.
- **Parámetros:** `mercado_id` (texto). Valores válidos: `SAN_CAMILO`, `ALTIPLANO`, `RIO_SECO` (sin distinguir mayúsculas).
- **Retorna** (salida estructurada `ReglasSalida`): `mercado_id`, `nombre`, `monto_minimo` (S/), `permite_delivery`, `costo_delivery` (S/), `hora_apertura`, `hora_cierre` (0-23).
- **Error:** mercado desconocido → `ToolError` con la lista de valores válidos.

### `validar_pedido(mercado_id, monto, modalidad, hora)` — solo lectura
- **Qué hace:** comprueba si un pedido cumple monto mínimo, horario y disponibilidad de delivery, sin guardar nada.
- **Parámetros:** `mercado_id` (como arriba); `monto` (número en soles, > 0 y ≤ 10000, p. ej. `25.50`); `modalidad` (`RECOJO` o `DELIVERY`); `hora` (entero 0-23).
- **Retorna** (`ValidacionPedido`): `mercado_id`, `modalidad`, `monto`, `costo_envio`, `total`, `valido`, `motivo`.
- **Errores:** valor fuera de formato o rango → `ToolError` que indica el formato correcto. Regla de negocio incumplida → `valido=false` + `motivo`.

### `consultar_stock(producto_id)` — solo lectura
- **Qué hace:** informa las unidades disponibles de un producto; no reserva ni descuenta.
- **Parámetros:** `producto_id` (texto). Valores válidos: `PROD-1`, `PROD-2` (sin distinguir mayúsculas).
- **Retorna** (`StockProducto`): `producto_id`, `stock`, `disponible`.
- **Error:** producto desconocido → `ToolError` con los valores válidos.

### `registrar_pedido_borrador(mercado_id, producto_id, cantidad, monto, hora, modalidad="RECOJO")` — ESCRITURA (solo crea)
- **Qué hace:** crea `agentes/mcp/borradores/BORRADOR-NNN.json` con un pedido en estado `BORRADOR`, tras validar mercado, producto, stock y reglas.
- **Parámetros:** `mercado_id`, `producto_id` (como arriba); `cantidad` (entero 1-100); `monto` (soles, > 0 y ≤ 10000); `hora` (entero 0-23); `modalidad` (`RECOJO` por defecto, o `DELIVERY`).
- **Retorna** (`BorradorCreado`): `pedido_id`, `archivo` (ruta relativa), `estado` (`BORRADOR`), `total` (monto + envío).
- **Errores:** entrada inválida, stock insuficiente o regla del mercado incumplida → `ToolError` que explica cómo corregir; no se crea ningún archivo.
- **Anotaciones:** `read_only_hint=False, destructive_hint=False, idempotent_hint=False, open_world_hint=False`.

## 3. Por qué la herramienta de escritura no causa daño irreversible

1. **Solo crea.** El archivo se abre con modo exclusivo `"x"`: si el nombre ya existe, falla y se prueba el número siguiente. No existe ningún camino que abra un archivo existente para escribir, ni que borre.
2. **Efecto acotado.** Escribe únicamente en `agentes/mcp/borradores/` (ruta fija, sin parámetros de ruta del usuario) y su contenido es un JSON de campos validados; ningún texto libre del modelo llega al archivo.
3. **Sin efectos colaterales de negocio.** Un borrador no cobra, no reserva ni descuenta stock y no notifica a comerciantes; el flujo de pago (`confirmar_y_pagar`) no se expone.
4. **Reversible.** Eliminar un borrador equivale a borrar un archivo nuevo; no hay datos previos que se pierdan. Además, el host debe pedir aprobación humana por no ser de solo lectura.
