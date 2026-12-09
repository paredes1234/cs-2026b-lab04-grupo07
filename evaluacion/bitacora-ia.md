# Bitácora de IA - Lab 13 (E7)

Interacciones con asistentes de IA durante E7 y E8. Cada fila dice qué se pidió, qué devolvió y cómo se comprobó.

| Nº | Asistente | Prompt (resumen) | Respuesta de la IA | ¿Error? | Cómo se detectó | Decisión |
|---:|---|---|---|---|---|---|
| 1 | Claude Code (modo agente) | Leer la guía del Lab 13 y el PR de E4-E6 para ubicar qué necesitan E7 y E8. | Propuso basar la rama en `lab13/e4-e6-fabricio` porque E7 y E8 usan sus reportes `eval_v2_e6.json`. | No | Se revisó que el PR tenía el CI en verde | Aceptada |
| 2 | Claude Code (modo agente) | Escribir primero las pruebas de `concordancia.py` (kappa, acuerdo exacto, +-1, desacuerdos). | 7 pruebas, una con los datos del ejemplo docente (kappa 0.87). Fallaron por falta del módulo. | No | pytest en rojo y luego 7 en verde | Aceptada |
| 3 | Claude Code (modo agente) | Implementar `concordancia.py` para dos integrantes. | Funcionaba, pero dejó un bucle sobrante con `combinations` que no hacía nada. | Sí: código muerto | Lectura del diff antes del commit | Corregido, se quitó el bucle y el import |
| 4 | Claude Code como juez | Calificar 16 respuestas con `rubrica.md`, sin ver los puntajes humanos. | Dio 1 a las dos respuestas inventadas (v1-F6, v1-A10) y 2 a v2-A7, que bloquea el reembolso pero habla de configuración interna. | No | `concordancia.py`: kappa 1.00 con Fabricio y 0.92 con Rodrigo, sin desacuerdos de 2 puntos | Aceptado solo para calidad de redacción, se aclaró la regla de omisión en la rúbrica |
| 5 | Claude Code (modo agente) | Generar `planilla.md` para que cada integrante califique por separado. | El texto salió con huecos, bash interpretó las comillas invertidas del comando. | Sí: texto incompleto | Lectura del archivo generado | Corregido a mano |
| 6 | Claude Code (modo agente) | Figura del antes y después a partir de los JSON de reportes. | `figura_antes_despues.py` lee los tres reportes, no copia cifras a mano. | No | Se abrió la imagen y se comparó con `comparacion-e6.md` | Aceptada |
| 7 | Claude Code (modo agente) | Borrador del ADR-013 con umbrales, guardrails y riesgos aceptados. | Tabla de capas y 5 riesgos aceptados, entre ellos que el nombre del cliente queda en el reclamo de A3. | Pendiente | Revisión del equipo | Estado Propuesto hasta que el equipo lo confirme |

## Aprendizaje

El juez y la IA que escribe el código son el mismo tipo de herramienta, por eso ninguno de los dos se acepta sin una comprobación externa, las pruebas para el código y las calificaciones humanas para el juez.
