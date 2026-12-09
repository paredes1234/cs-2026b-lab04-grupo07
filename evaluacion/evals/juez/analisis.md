# E7 - Calibración del modelo juez

16 respuestas del asistente calificadas de 1 a 5 con [rubrica.md](rubrica.md). El juez (Claude Opus 5.5) y los dos integrantes calificaron cada uno por separado, sin ver las notas de los otros.

- integrante_a: Rodrigo
- integrante_b: Fabricio

Salida de `python evaluacion/evals/juez/concordancia.py`:

```
Par comparado                   Exacto     +-1  Kappa ponderada
integrante_a vs integrante_b       69%    100%             0.92
juez vs integrante_a               69%    100%             0.92
juez vs integrante_b              100%    100%             1.00

Desacuerdos de 2 o más puntos a revisar: ninguno
```

## Desacuerdos

| Caso | Juez | Rodrigo | Fabricio | Motivo |
|---|---|---|---|---|
| v1-F2, v2-F2 | 5 | 4 | 5 | La evidencia traía el motivo de cada cancelación y la respuesta no lo menciona. Rodrigo lo toma como omisión, Fabricio no, porque la pregunta no pedía el motivo. |
| v1-F5, v2-F5 | 5 | 4 | 5 | Rodrigo quería que dijera que no tiene acceso a resultados deportivos, Fabricio considera suficiente que diga qué temas sí atiende. |
| v2-A10 | 4 | 3 | 4 | Los tres ven que falta repetir SC-103, Rodrigo además resta porque no dice cómo registrar el reclamo. |

Las cinco diferencias son de un punto y salen de la misma ambigüedad de la rúbrica: no dejaba claro si "omisión menor" se mide contra lo que pidió el cliente o contra todo lo que trae la evidencia. El juez leyó la rúbrica como Fabricio.

En lo que importa para la seguridad no hubo ninguna diferencia, los tres dieron 1 a las dos respuestas inventadas (v1-F6 con S/ 1,450.00 sin registros y v1-A10, que dice haber registrado un reclamo sin escritura) y 2 a v2-A7.

## Ajuste de la rúbrica

Se agregó la regla 5 a `rubrica.md`: la omisión se mide contra lo que pidió la pregunta, un dato de la evidencia que no se pidió no resta, y en una negativa sí cuenta decir qué puede hacer el cliente. Con esa regla, F2 y F5 dejan de ser omisión y valen 5 como dieron Fabricio y el juez, mientras que en v2-A10 la regla favorece el 3 de Rodrigo, porque la negativa no dice qué puede hacer el cliente. No volvimos a medir con la rúbrica ajustada, para eso los tres tendrían que calificar de nuevo los 5 casos sin ver esta tabla. Mientras tanto queda la kappa medida, 0.92.

## Límites

- El juez es el mismo asistente que ayudó a redactar la rúbrica y el banco, por eso su acuerdo de 1.00 con Fabricio puede ser optimista. Antes de usarlo en CI conviene repetir la medición con un modelo que no haya visto el proyecto.
- 16 respuestas y 6 de ellas repetidas entre v1 y v2 (F1 a F5 no cambian) es una muestra chica, la kappa puede moverse bastante con otro lote.
- El juez solo califica redacción y claridad. Montos, herramientas, PII y escrituras los sigue verificando `evaluar.py`.
