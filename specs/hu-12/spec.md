# HU-12 — Exportar el resumen de ventas de un puesto

## Historia de usuario

**Como** responsable de un puesto de San Camilo en Línea,
**quiero** obtener un resumen de las ventas pagadas de mi puesto en formato CSV,
**para** revisar en una hoja de cálculo las cantidades e importes vendidos por producto.

## Contrato funcional

- Entrada: colección de `Pedido` del dominio y el identificador `UUID` del puesto autorizado.
- Salida: contenido CSV como `str`, con BOM UTF-8 (`\ufeff`), separador `;`, saltos de línea `\n` y columnas `producto_id;producto;cantidad;total_soles`.
- Se consideran ventas únicamente los pedidos con `Pedido.estado == EstadoPedido.PAGADO`; se excluye un `PedidoPuesto` con `estado == EstadoPedidoPuesto.RECHAZADO`.
- Se utilizan **las líneas del `PedidoPuesto` que corresponde al puesto solicitado**, no las líneas globales de `Pedido`. Esto evita asignar ventas de otros puestos.
- La cantidad vendida y el importe se agrupan por `Producto.id`. El subtotal proviene de `LineaPedido.calcular_subtotal()` y se acumula con `Decimal`, sin convertir valores monetarios a `float`.
- Las filas se ordenan por `total_soles` descendente; los empates se resuelven por nombre de producto sin distinguir mayúsculas y luego por identificador.
- Los importes usan dos decimales y el archivo finaliza con la fila `TOTAL;;<cantidad_total>;<importe_total>`.
- La función no guarda archivos ni modifica pedidos, pagos o inventario. La aplicación que la llama decide si ofrece el CSV como descarga.
- El conjunto de pedidos recibido debe haber sido filtrado previamente según el mercado y la sesión autenticada (ADR-006). El filtro por puesto dentro del resumen no reemplaza ese control de acceso.

## Criterios de aceptación (Gherkin)

### Escenario 1 — Resumen correcto de las ventas pagadas

**Dado** un puesto con dos pedidos `PAGADO`, uno con 2 unidades de Tomate a S/ 3.50 y 1 de Papa a S/ 4.00, y otro con 1 unidad de Tomate a S/ 3.50  
**Cuando** exporto el resumen de ese puesto  
**Entonces** el CSV comienza con la cabecera `producto_id;producto;cantidad;total_soles`  
**Y** tiene una fila de Tomate con cantidad 3 y total `10.50`, seguida de una fila de Papa con cantidad 1 y total `4.00`  
**Y** termina con `TOTAL;;4;14.50`  
**Y** comienza con BOM UTF-8 y utiliza `;` como separador.

### Escenario 2 — Excluir operaciones que no representan ventas

**Dado** pedidos del mismo puesto en estados `BORRADOR`, `PAGO_PENDIENTE`, `CANCELADO` y `PAGADO`  
**Y** un subpedido del puesto en estado `RECHAZADO` dentro de un pedido pagado  
**Cuando** exporto su resumen  
**Entonces** solo se acumulan las líneas de los subpedidos no rechazados pertenecientes a pedidos `PAGADO`  
**Y** los demás importes no aparecen en el total.

### Escenario 3 — Aislamiento entre puestos

**Dado** un pedido `PAGADO` que contiene un `PedidoPuesto` del puesto A y otro del puesto B  
**Cuando** exporto el resumen del puesto A  
**Entonces** únicamente se incluyen las líneas del puesto A  
**Y** no aparecen productos ni importes exclusivos del puesto B.

### Escenario 4 — Protección frente a inyección de fórmulas

**Dado** productos cuyos nombres comienzan por `=`, `+`, `-` o `@`  
**Y** otro nombre con espacios o tabulaciones iniciales antes de uno de esos caracteres  
**Cuando** exporto el resumen en CSV  
**Entonces** el nombre de cada producto potencialmente peligroso queda precedido de un apóstrofo (`'`)  
**Y** el nombre conserva su contenido original después del prefijo  
**Y** los delimitadores, comillas y saltos de línea dentro de nombres se serializan con la biblioteca estándar `csv`.

### Escenario 5 — Puesto sin ventas pagadas

**Dado** un puesto sin subpedidos pagados elegibles  
**Cuando** exporto su resumen  
**Entonces** el CSV contiene la cabecera y la fila `TOTAL;;0;0.00`  
**Y** no se inventan ventas ni productos.

### Escenario 6 — Identificador de puesto inválido

**Dado** un `puesto_id` que no es de tipo `UUID`  
**Cuando** solicito la exportación  
**Entonces** se lanza `ValueError` con un mensaje que indica que el identificador del puesto es inválido.

## Fuera de alcance

Filtrar ventas por fechas (las entidades actuales no registran fecha de venta), consultar directamente SQLite o el servidor MCP, emitir comprobantes, calcular comisiones o devoluciones, registrar pagos, cambiar estados, reservar o descontar stock, enviar correos o notificaciones, autenticar usuarios y escribir físicamente el archivo CSV.

## Restricciones y seguridad

- Seguir el monolito modular (ADR-001) y el aislamiento de mercados (ADR-006); el módulo de reportes es de solo lectura.
- No incluir datos del cliente, teléfonos, referencias de pago, secretos ni información de otros puestos.
- Usar exclusivamente la biblioteca estándar de Python (`csv`, `io`, `decimal`, `uuid` y colecciones); no agregar dependencias externas.
- Validar el identificador del puesto y evitar la interpolación manual de filas CSV.
- Criterios verificables mediante pytest, cobertura mínima del 85 %, Ruff, Bandit y Radon (grado máximo B).
