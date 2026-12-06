# Plan técnico — HU-12: resumen de ventas de un puesto

## Módulo y contrato

- Crear `src/reportes/__init__.py` y `src/reportes/resumen_ventas.py`, sin modificar los módulos existentes salvo que una prueba justifique un cambio independiente.
- Exponer una función pura `exportar_resumen_ventas_puesto(pedidos: Iterable[Pedido], puesto_id: UUID) -> str`.
- La función devuelve texto CSV, no crea archivos, no consulta la base de datos y no accede a servicios externos.
- Crear pruebas en `tests/test_lab12_resumen_ventas.py` con objetos ficticios y valores conocidos, sin red ni persistencia.

## Reutilización del proyecto

- Importar `Pedido`, `PedidoPuesto`, `LineaPedido`, `Producto`, `Puesto`, `EstadoPedido` y `EstadoPedidoPuesto` desde `src.pedidos.dominio` cuando sea necesario.
- Utilizar `Pedido.pedidos_puesto` para identificar las líneas del puesto de interés; comparar `PedidoPuesto.puesto.id` con el UUID de entrada.
- Reutilizar `LineaPedido.calcular_subtotal()` para el importe de cada línea, sin duplicar la fórmula de negocio.
- Filtrar por `EstadoPedido.PAGADO` y excluir `EstadoPedidoPuesto.RECHAZADO`, según los criterios de aceptación.
- Mantener el aislamiento de mercado de ADR-006: los pedidos entregados al caso de uso deben estar autorizados y filtrados aguas arriba. Esta función no es un mecanismo de autenticación.

## Formato de exportación

- Usar `csv.writer` sobre `io.StringIO`, con `delimiter=";"` y `lineterminator="\n"`.
- Anteponer BOM (`"\ufeff"`) al texto devuelto para facilitar su apertura en Excel con UTF-8.
- Columnas: `producto_id;producto;cantidad;total_soles`. Incluir UUID de producto para distinguir identificadores distintos con el mismo nombre.
- Agrupar por `Producto.id`; sumar cantidades y subtotales de tipo `Decimal`, formateados a dos decimales.
- Ordenar por importe descendente, y ante empates por nombre (`casefold()`) e identificador de producto.
- Última fila: `TOTAL;;<cantidad_total>;<importe_total>`; cuando no hay ventas, `TOTAL;;0;0.00`.
- Función de saneamiento para los nombres que comienzan con `=`, `+`, `-` o `@`, incluso después de espacios o tabulaciones iniciales: anteponer apóstrofo y conservar el texto original.

## Orden de desarrollo (TDD)

1. **Rojo:** implementar pruebas de los seis escenarios de `spec.md` y demostrar su fallo porque el módulo aún no existe.
2. **Verde parcial:** crear el módulo con el contrato, filtrar por estados y puestos, agregar filas por producto.
3. **Verde completo:** serializar CSV con BOM, orden, fila TOTAL y saneamiento de nombres.
4. **Refactorización y compuertas:** ejecutar pruebas y siete compuertas; corregir la implementación sin modificar pruebas para ocultar fallos.
5. **Revisión:** revisar los diffs de cada tarea y documentar prompts, respuestas y decisiones de la IA en `docs/lab12/sesion-ia.md`.

## Qué no hacer

- No copiar `agroconecta/reportes/ventas.py` ni su modelo de productor: pertenece al ejemplo del docente y tiene otra estructura.
- No modificar `src/mercados`, los flujos de cobro ni los estados de pedido para facilitar la exportación.
- No contar subpedidos de otro puesto ni pedidos sin estado `PAGADO`.
- No introducir fechas inventadas, dependencias externas, SQL, comandos de shell, escritura de archivos, llamadas HTTP o MCP.
- No convertir los importes monetarios a `float`, no ensamblar CSV mediante concatenación manual y no exponer datos privados.

## Verificación prevista

```bash
python -m pytest -q tests/test_lab12_resumen_ventas.py
python calidad/verificar.py src.reportes.resumen_ventas --pruebas tests/test_lab12_resumen_ventas.py
```

La primera ejecución de pytest en T1 debe fallar (rojo). El verificador completo se ejecuta tras crear el módulo y se espera que alcance las siete compuertas en verde al finalizar la implementación de E3. La línea base 7/7 de E1 corresponde a `src.mercados`, no al nuevo módulo.
