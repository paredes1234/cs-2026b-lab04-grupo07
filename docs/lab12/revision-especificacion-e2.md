# Revisión de la especificación — E2, Laboratorio 12

## Solicitud al asistente

> A partir de la historia sugerida para San Camilo en Línea, «exportar el resumen de ventas de un puesto», redacta un borrador de `spec.md` con escenarios Gherkin y un caso de seguridad sobre inyección de fórmulas en nombres de productos. Respeta el monolito modular existente y no implementes el código.

## Borrador inicial propuesto por el asistente

**Historia:** Como comerciante quiero descargar un CSV con las ventas de mi puesto para revisar las cantidades y los importes.

- **Escenario 1:** un puesto con ventas obtiene filas por producto y una fila total.
- **Escenario 2:** los pedidos no pagados no forman parte del resumen.
- **Escenario 3:** los datos de otro puesto no deben aparecer en el archivo.
- **Escenario 4 (seguridad):** un nombre de producto que empieza por `=` debe exportarse sin ejecutarse como fórmula.

**Fuera de alcance del borrador:** envío por correo y generación de PDF.

## Revisión técnica del borrador frente al repositorio

1. El borrador no establecía de dónde salen los datos. El modelo existente contiene `Pedido`, `PedidoPuesto`, `Producto` y `LineaPedido` en `src/pedidos/dominio.py`; la versión final toma las líneas del subpedido correspondiente al puesto solicitado.
2. No definía cuáles estados representan una venta. Se especificó el filtro `EstadoPedido.PAGADO` y se excluyen subpedidos `RECHAZADO`.
3. No indicaba cómo evitar mezclar productos y cobros entre puestos. Se añadió un escenario de aislamiento y se mantuvo el requisito de prefiltrado por mercado de ADR-006.
4. Solo cubría el prefijo `=`. El escenario de seguridad ahora verifica `=`, `+`, `-` y `@`, también tras espacios y tabulaciones, sin sustituir la serialización CSV estándar.
5. No había formato verificable. Se definieron columnas, separador `;`, BOM UTF-8, orden de filas, operaciones con `Decimal` y fila `TOTAL`.
6. Se añadieron escenarios de puesto sin ventas y UUID inválido; no se incluyó filtro temporal porque las entidades existentes no tienen fecha de venta.
7. La especificación final mantiene fuera de alcance los cobros, notificaciones, consultas directas a base de datos, autenticación y escritura física del CSV.

## Resultado de la revisión técnica

La versión consolidada está en `specs/hu-12/spec.md`; las decisiones de implementación están en `plan.md` y la secuencia TDD está en `tasks.md`. La especificación no introduce código productivo ni modifica los modelos existentes.
