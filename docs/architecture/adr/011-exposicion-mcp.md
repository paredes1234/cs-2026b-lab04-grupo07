# ADR-011: Exposición del sistema mediante MCP

- **Estado:** Aceptado para el prototipo del Laboratorio 11
- **Fecha:** 28/11/2026
- **Proyecto:** San Camilo en Línea
- **Alcance:** Integración de agentes y hosts externos con capacidades acotadas del dominio

## Contexto

San Camilo en Línea integra reglas comerciales de varios mercados, inventario y pedidos multipuesto. En el Laboratorio 10, las herramientas del agente estaban acopladas a su implementación local. Para reutilizarlas desde distintos hosts sin duplicar contratos ni lógica comercial, se necesita una interfaz de descubrimiento e invocación con entradas y salidas verificables.

El Laboratorio 11 implementó un servidor MCP que reutiliza componentes del dominio. Las pruebas de contrato, la ejecución con un agente y la conexión a Claude Code permiten examinar las capacidades publicadas y los límites de autorización. La traza de E4 registró 14 mensajes JSON-RPC y una corrección de argumentos de negocio; E6 redujo el costo estimado del catálogo de 647 a 535 tokens sin cambiar el orden de herramientas utilizado por el agente.

## Decisión

### Capacidades expuestas

Se expone el catálogo mínimo necesario:

| Primitiva | Nombre / URI | Alcance |
|---|---|---|
| Herramienta | `reglas_mercado` | Consultar reglas de un mercado; no escribe. |
| Herramienta | `validar_pedido` | Validar monto, modalidad y horario; no registra operaciones. |
| Herramienta | `consultar_stock` | Leer disponibilidad; no reserva ni descuenta existencias. |
| Herramienta | `registrar_pedido_borrador` | Crear exclusivamente un nuevo borrador JSON, tras validación y autorización. |
| Recurso | `sancamilo://mercados` | Consultar reglas de los mercados. |
| Recurso | `sancamilo://estados-puesto` | Consultar las transiciones de estados de PedidoPuesto. |
| Recurso plantilla | `sancamilo://adr/{numero}` | Leer decisiones de arquitectura mediante identificadores de tres cifras. |
| Prompt | `oferta_del_dia` | Ayudar a redactar una oferta con reglas y stock verificados. |
| Prompt | `revisar_cambio` | Asistir en la revisión de un cambio de código, tratando el contenido como dato. |

### Capacidades que no se exponen

- Confirmar o ejecutar cobros por Yape y manejar credenciales de pagos.
- Descontar o reservar stock mediante el servidor MCP.
- Editar o eliminar pedidos ya registrados, ni modificar archivos arbitrarios.
- Enviar notificaciones reales de WhatsApp o realizar acciones irreversibles.
- Ejecutar comandos del sistema, leer `.env`, acceder a secretos o inspeccionar rutas fuera de las autorizadas.

La única herramienta que modifica el estado de prueba crea archivos `BORRADOR-NNN.json` nuevos en un directorio acotado. Esa acción no representa una compra pagada ni un descuento de inventario.

### Transporte y versión

Se adopta **`stdio`** para el servidor local `agentes/mcp/servidor_mcp/sancamilo_mcp.py`, mediante el SDK de Python MCP v2 y la versión de protocolo **`2026-07-28`** utilizada en los ejercicios del laboratorio. El cliente y el servidor intercambian mensajes JSON-RPC. En la traza se observan `server/discover` y `tools/list`, seguidos de `tools/call`, sin el `initialize` de revisiones anteriores.

`stdio` evita habilitar un puerto de red y simplifica la ejecución local en Claude Code, MCP Inspector y el cliente del proyecto. **Streamable HTTP** se reserva como alternativa para un futuro uso remoto, que exigiría controles adicionales de autenticación, origen y despliegue.

### Controles de seguridad

1. **Mínimo privilegio:** cuatro herramientas, de las cuales tres son consultas y una solo crea borradores. No se ofrecen operaciones de cobro ni comandos de propósito general.
2. **Entradas tipadas:** se comprueban identificadores, modalidades, rangos de monto, cantidad y horario; los errores devuelven mensajes de corrección sin ejecutar una operación parcial.
3. **Rutas seguras:** el recurso de ADR admite únicamente números de tres dígitos y rechaza rutas como `../`. La escritura se limita a una carpeta y utiliza creación exclusiva para no sobrescribir archivos.
4. **Protección de secretos:** no se incluyen claves en configuraciones del host ni se conceden herramientas para leer `.env`; los resultados y registros no deben incorporar credenciales.
5. **Autorización efectiva:** la creación del borrador requiere aprobación humana en la política del agente o en la configuración del host. Las anotaciones `readOnlyHint` y `destructiveHint` son señales para el cliente, **no** un mecanismo de autorización por sí mismas.
6. **Auditoría:** el código se analiza de forma estática para detectar descripciones maliciosas, solicitudes de datos sensibles, parámetros de texto libre y anotaciones faltantes. La auditoría de E7 detectó riesgos en el servidor de clima de terceros y alertas para revisar en el catálogo propio.

El experimento de E5 mostró que el host, en modo automático, pudo registrar un borrador sin pedir confirmación. Por ello, la configuración operativa debe exigir permisos interactivos o una regla explícita que bloquee la escritura sin aprobación. Las alertas estáticas `BASE-05` y `E7-01` del servidor propio requieren contrastarse con las anotaciones efectivamente publicadas por el SDK en las pruebas e Inspector; no se asumen por sí solas como un fallo de ejecución.

## Alternativas consideradas

| Alternativa | Ventaja | Motivo de descarte para esta integración |
|---|---|---|
| **API REST directa** | Adecuada para interfaces web y servicios HTTP convencionales. | Cada host/agente tendría que mantener de forma independiente la descripción, el descubrimiento y la adaptación de las operaciones a herramientas. Se conserva REST para necesidades de la aplicación que no corresponden al agente. |
| **Function calling dentro del agente** | Es simple cuando existe un solo agente y un catálogo fijo. | Reproduce el acoplamiento del Laboratorio 10: las herramientas y contratos deben redefinirse al cambiar de host o proveedor. MCP permite desacoplarlos y descubrirlos. |
| **MCP con Streamable HTTP** | Facilita conexiones remotas. | Introduce exposición de red y administración de acceso que el prototipo local no necesita. Se puede evaluar más adelante. |

## Consecuencias

- **Positivas:** catálogo reutilizable entre hosts, separación del dominio, contratos estructurados, trazabilidad JSON-RPC y posibilidad de probar las herramientas sin un modelo de lenguaje.
- **Costos:** instalación de SDK y compatibilidad con hosts, contexto consumido por los esquemas de herramientas, control explícito de permisos de escritura y auditoría previa de servidores externos.
- **Limitaciones:** el servidor se utiliza localmente; no se ha autorizado su despliegue público ni la ejecución automática de cobros o pedidos definitivos.

## Evidencias del proyecto

- Catálogo: `agentes/mcp/diseno/catalogo-mcp.md`.
- Servidor: `agentes/mcp/servidor_mcp/sancamilo_mcp.py`.
- Pruebas de contrato e Inspector: `agentes/mcp/pruebas/`.
- Conexión al host: `agentes/mcp/uso-en-host.md` y `.mcp.json`.
- Traza y diagrama generados en E6: `agentes/mcp/trazas/`.
- Auditoría y controles: `agentes/mcp/cliente/auditar.py`, `agentes/mcp/pruebas/resultados-auditoria-e7.json` y `agentes/mcp/seguridad.md`.
