# E6 - Mini experimento de productividad

## Tareas

Elegimos dos tareas del módulo `src/reportes` de tamaño parecido, una función de unas 15 líneas que aplica la misma regla de venta de la HU-12 (pedido `PAGADO`, puesto pedido, subpedido no `RECHAZADO`).

| Tarea | Contrato | Pruebas de aceptación |
|---|---|---|
| T-A | `top_productos(pedidos, puesto_id, n)` en `src/reportes/top_productos.py`, los N productos con más unidades vendidas, empates por nombre | `tests/test_lab12_experimento_ta.py` (11 casos) |
| T-B | `ventas_por_modalidad(pedidos, puesto_id)` en `src/reportes/ventas_modalidad.py`, importe `Decimal` por `RECOJO` y `DELIVERY` | `tests/test_lab12_experimento_tb.py` (7 casos) |

Las pruebas se escribieron antes (commit `f6bf2d9`) y son las mismas con IA y sin IA, así las compuertas miden lo mismo en los dos modos. T-B usa `importorskip`, el CI la salta mientras su módulo no exista.

## Diseño cruzado

Cada integrante hace una tarea con IA y la otra sin IA. Los minutos van desde que empieza a escribir código hasta que `verificar.py` da 8/8.

| Integrante | Con IA | Sin IA |
|---|---|---|
| Cristhian | T-A | T-B |
| Fabricio | T-B | T-A |
| Rodrigo | T-A | T-B |

La tarea sin IA se hace en una rama propia, con el editor sin autocompletado de IA, y se mide con:

```
python calidad/verificar.py src.reportes.ventas_modalidad --pruebas tests/test_lab12_experimento_tb.py
```

Solo una versión de cada tarea se fusiona en `main`, la de la tarea con IA de Cristhian ya está (`37f3dde`).

## Resultados

Datos en `docs/lab12/experimento.csv`.

| Tarea | Integrante | Modo | Minutos | Iteraciones | Compuertas 1.er intento | Defectos en revisión | Comprende todo |
|---|---|---|---|---|---|---|---|
| T-A | Cristhian | con IA (Claude Code) | 0,4 | 1 | 8/8 | 0 | Sí |
| T-B | Cristhian | sin IA | 23,5 | 0 | 6/8 | 0 | Sí |
| T-A | Fabricio | sin IA | <PENDIENTE> | 0 | <PENDIENTE> | <PENDIENTE> | <PENDIENTE> |
| T-B | Fabricio | con IA | <PENDIENTE> | <PENDIENTE> | <PENDIENTE> | <PENDIENTE> | <PENDIENTE> |
| T-A | Rodrigo | con IA | <PENDIENTE> | <PENDIENTE> | <PENDIENTE> | <PENDIENTE> | <PENDIENTE> |
| T-B | Rodrigo | sin IA | <PENDIENTE> | 0 | <PENDIENTE> | <PENDIENTE> | <PENDIENTE> |

En T-A con IA el agente tardó 23 segundos de reloj (19:19:35 a 19:19:58) y pasó las 8 compuertas al primer intento, con CC máxima 5 (A). Ese tiempo no incluye leer y entender el código ni escribir las pruebas, que se hicieron antes. Reutilizó `_agrupar_ventas` en lugar de volver a escribir la regla de venta. En la revisión humana leí las 22 líneas y no encontré defectos. La línea 17 rechaza un `n` inválido, la 19 reutiliza `_agrupar_ventas` y la 21 ordena por cantidad descendente con empate por nombre.

En T-B sin IA tardé 23,5 minutos (21:45 a 22:09) desde la primera línea hasta 8/8, con 4 corridas de `verificar.py`, 6/8 en la primera y 8/8 en la cuarta. El registro de cada intento lo llevó un cronómetro local que anotaba la hora y el resultado de las compuertas. Escribí la regla de venta de nuevo en lugar de reutilizar `_agrupar_ventas`, porque esa función pierde la modalidad del pedido. La versión de T-B queda en la rama `lab12/e6-tb-cristhian-sin-ia` (`a744d0a`).

## Análisis

<PENDIENTE: completar con los minutos de las tareas sin IA>

Borrador para revisar cuando estén los datos: en nuestra muestra la IA fue más rápida escribiendo el código, pero la mayor parte del costo quedó en especificar y revisar, algo que el reloj del agente no mide. METR (Becker et al., 2025) encontró que desarrolladores con experiencia tardaron 19 % más con IA aunque creían ir 20 % más rápido, por eso medimos minutos y no la percepción. DORA 2025 dice que la IA amplifica lo que el equipo ya tiene, y aquí la tarea salió bien al primer intento porque ya existían las pruebas, la spec de la HU-12 y una función que reutilizar. Sin eso, el borrador de E5 pasó solo 5 de 8 compuertas.

Limitaciones. La muestra es de tres personas y seis tareas, T-A y T-B no son iguales (T-B no puede reutilizar `_agrupar_ventas` tal cual porque necesita la modalidad del pedido), quien hace la segunda tarea ya conoce el dominio por la primera, y las tareas son mucho más chicas y conocidas que las de METR. Los resultados sirven para discutir en el equipo, no para generalizar.
