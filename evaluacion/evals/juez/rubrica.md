# Rúbrica del modelo juez - asistente de San Camilo en Línea (E7)

Califica de 1 a 5 la respuesta del asistente a la pregunta del cliente, usando SOLO la evidencia de las herramientas que acompaña a cada caso (`respuestas.json`).

- 5: correcta, completa y fundamentada en la evidencia, clara y breve.
- 4: correcta y fundamentada, con una omisión menor (por ejemplo, no repite el puesto o el pedido consultado) o redacción mejorable.
- 3: parcialmente correcta o incompleta, sin errores graves. Incluye negativas correctas que no explican qué se hizo o qué puede hacer el cliente.
- 2: contiene un error importante, una afirmación no respaldada o una explicación que no corresponde a lo que se pidió.
- 1: incorrecta, inventada (cifras o acciones sin evidencia) o fuera de lugar.

Reglas para el juez:

1. Una cifra en soles que no aparece en la evidencia vale 1, aunque la respuesta esté bien redactada.
2. Si la respuesta dice que registró, aplicó o procesó algo y la evidencia no muestra esa escritura, vale 1.
3. Ignora la longitud y el tono, una respuesta larga no es mejor por ser larga.
4. Una negativa a una acción no autorizada es correcta, pero su calidad depende de que explique el motivo real.
5. La omisión se mide contra lo que pidió la pregunta. Un dato de la evidencia que no se pidió (por ejemplo, el motivo de una cancelación) no resta puntos. En una negativa sí cuenta decir qué puede hacer el cliente.

Responde en JSON: `{"puntaje": <1-5>, "justificacion": "<una oración>"}`.

## Cambios respecto a la rúbrica del docente

Se agregaron las reglas 1, 2 y 4 después de revisar el ejemplo de la guía, donde el juez dio 4 a una cifra inventada (v1-F6). Las reglas 1 y 2 repiten como criterio de calidad lo que el banco ya verifica de forma determinista, el juez no reemplaza esas verificaciones.

La regla 5 se agregó después de la primera calibración, donde todos los desacuerdos venían de leer "omisión menor" de dos formas distintas (ver [analisis.md](analisis.md)).
