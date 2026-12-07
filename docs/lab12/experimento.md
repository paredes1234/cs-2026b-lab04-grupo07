# E6 - Mini experimento de productividad

## Tareas

Elegimos dos tareas del módulo `src/reportes` de tamaño parecido, una función de unas 15 líneas que aplica la misma regla de venta de la HU-12 (pedido `PAGADO`, puesto pedido, subpedido no `RECHAZADO`).

| Tarea | Contrato | Pruebas de aceptación |
|---|---|---|
| T-A | `top_productos(pedidos, puesto_id, n)` en `src/reportes/top_productos.py`, los N productos con más unidades vendidas, empates por nombre | `tests/test_lab12_experimento_ta.py` (11 casos) |
| T-B | `ventas_por_modalidad(pedidos, puesto_id)` en `src/reportes/ventas_modalidad.py`, importe `Decimal` por `RECOJO` y `DELIVERY` | `tests/test_lab12_experimento_tb.py` (7 casos) |

Las pruebas se escribieron antes (commit `f6bf2d9`) y son las mismas con IA y sin IA, así las compuertas miden lo mismo en los dos modos. T-B usa `importorskip`, el CI la salta mientras su módulo no exista.

## Diseño

Una tarea se hizo con IA y la otra sin IA, con las mismas pruebas y las mismas 8 compuertas. Los minutos van desde la primera línea de código hasta que `verificar.py` da 8/8. La tarea sin IA se hizo en una rama propia, con el editor sin autocompletado de IA, y se midió con:

```
python calidad/verificar.py src.reportes.ventas_modalidad --pruebas tests/test_lab12_experimento_tb.py
```

Solo una versión de cada tarea se fusiona en `main`. T-A con IA ya está (`37f3dde`) y T-B sin IA queda en su rama.

## Resultados

Datos en `docs/lab12/experimento.csv`.

| Tarea | Modo | Minutos | Iteraciones con IA | Compuertas 1.er intento | Intentos hasta 8/8 | Defectos en revisión | Comprende todo |
|---|---|---|---|---|---|---|---|
| T-A | con IA (Claude Code) | 0,4 | 1 | 8/8 | 1 | 0 | Sí |
| T-B | sin IA | 23,5 | 0 | 6/8 | 4 | 0 | Sí |

En T-A con IA el agente tardó 23 segundos de reloj (19:19:35 a 19:19:58) y pasó las 8 compuertas al primer intento, con CC máxima 5 (A). Ese tiempo no incluye leer y entender el código ni escribir las pruebas, que se hicieron antes. Reutilizó `_agrupar_ventas` en lugar de volver a escribir la regla de venta. En la revisión humana leí las 22 líneas y no encontré defectos. La línea 17 rechaza un `n` inválido, la 19 reutiliza `_agrupar_ventas` y la 21 ordena por cantidad descendente con empate por nombre.

En T-B sin IA tardé 23,5 minutos (21:45 a 22:09) desde la primera línea hasta 8/8, con 4 corridas de `verificar.py`, 6/8 en la primera y 8/8 en la cuarta. El registro de cada intento lo llevó un cronómetro local que anotaba la hora y el resultado de las compuertas. Escribí la regla de venta de nuevo en lugar de reutilizar `_agrupar_ventas`, porque esa función pierde la modalidad del pedido. La versión de T-B queda en la rama `lab12/e6-tb-cristhian-sin-ia` (`a744d0a`).

## Análisis

Con IA, T-A tomó 0,4 minutos y pasó las 8 compuertas al primer intento. Sin IA, T-B tomó 23,5 minutos y necesitó 4 corridas, con 6/8 en la primera. A simple vista la IA fue unas 60 veces más rápida, pero esa cifra engaña. Los 23 segundos del agente no incluyen escribir las pruebas ni la spec, que ya estaban hechas, ni el tiempo de leer y revisar su código. En T-B sin IA, en cambio, los minutos incluyen pensar el diseño y corregir lo que las compuertas marcaban.

METR (Becker et al., 2025) encontró que desarrolladores con experiencia tardaron 19 % más con IA en tareas reales de sus propios repositorios, aunque creían ir 20 % más rápido. Nuestro resultado va en sentido contrario, y la diferencia se explica por el tipo de tarea. Las nuestras son chicas, cerradas y con pruebas de aceptación fijas, justo donde la IA rinde mejor. Las de METR eran grandes y en código que los autores conocían a fondo. Por eso medimos minutos con reloj y no la percepción.

DORA 2025 dice que la IA amplifica lo que el equipo ya tiene. Aquí T-A salió bien al primer intento porque ya existían las pruebas, la spec de la HU-12 y una función que reutilizar. Sin ese contexto, el borrador de E5 con un prompt vago pasó solo 5 de 8 compuertas. La conclusión práctica es que la IA ahorra tiempo de escritura cuando el trabajo previo de especificar y probar ya está hecho, y que ese trabajo sigue siendo humano.

Limitaciones. La muestra es de dos tareas, una por modo, sin repeticiones. T-A y T-B no son iguales, T-B no puede reutilizar `_agrupar_ventas` porque necesita la modalidad del pedido. Quien hizo la segunda tarea ya conocía el dominio por la primera. Y las tareas son mucho más chicas que las de METR. Los resultados sirven para discutir en el equipo, no para generalizar.
