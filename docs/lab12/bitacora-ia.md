# E7 - Bitácora de IA del Lab 12

Registro de las interacciones con asistentes de IA durante la HU-12. Las evidencias salen de `sesion-ia.md`, `revision-especificacion-e2.md`, `revision-pr.md`, `compuertas-e5.md` y `experimento.md`.

| Nº | Asistente | Prompt (resumen) | Respuesta de la IA | ¿Error? | Cómo se detectó | Decisión |
|---:|---|---|---|---|---|---|
| 1 | Claude | Borrador de `spec.md` con escenarios Gherkin y un caso de seguridad para "exportar el resumen de ventas de un puesto". | 4 escenarios; sin fuente de datos, sin estados de venta, solo probaba el prefijo `=`. | Sí: especificación incompleta | Revisión contra `src/pedidos/dominio.py` | Corregida: 6 escenarios, estados `PAGADO`/`RECHAZADO`, `=`,`+`,`-`,`@` |
| 2 | ChatGPT | T1: pruebas pytest de los 6 escenarios, sin crear el módulo. | 24 casos que se recopilan y fallan. | No | pytest: 24 errores `ModuleNotFoundError` (rojo) | Aceptada |
| 3 | ChatGPT | T2 y T3: agrupar por puesto y CSV seguro con `implementar-tarea`. | T2: 16 pasan, 8 fallan; T3: 24 pasan. El saneamiento solo contemplaba espacios y tabulación antes de la fórmula. | Sí (latente): no saneaba CR/LF | No lo vio ninguna prueba ni compuerta de E3; lo halló la revisión de E4 (fila siguiente) | Aceptada en E3; corregida en E4 |
| 4 | Claude Code (modo agente) | Revisar el diff del PR #23 con una entrada concreta por hallazgo. | 6 hallazgos: 2 defectos del CSV (IA-1, IA-2), 1 falta de contrato (IA-3), 1 de proceso (IA-4), 2 falsos positivos (IA-5, IA-6). | Sí: 2 falsos positivos | Lectura del dominio y de `verificar.py` | Corregidos IA-1, IA-2 (7 de 10 pruebas nuevas en rojo antes, commit `c6c2ad6`); IA-3 → FF-04; IA-5 e IA-6 rechazados |
| 5 | Claude Code (modo `-p`) | "haz una funcion que exporte las ventas de un puesto a csv", sin AGENTS.md ni spec. | `exportar_ventas_puesto_csv`: escribe el nombre del cliente, no sanea fórmulas, abre un archivo con ruta, separador `,`, sin TOTAL. | Sí: fuga de datos, inyección CSV, E/S | Fuga: solo revisión humana. Fórmulas y formato: pruebas. `pathlib`: compuerta FF-04 | Rechazada, rama descartable; 5/8 (v0) y 6/8 (v1) compuertas |
| 6 | Claude Code (modo agente) | E6, T-A: `top_productos` con las pruebas ya escritas. | Reutilizó `_agrupar_ventas`; 11 pruebas y 8/8 compuertas al primer intento en 23 s. | No | Compuertas y pruebas; falta revisión humana | Aceptada, pendiente de confirmar que el equipo la entiende |

## Errores de la IA y qué los detectó

| Error | Lo detectó |
|---|---|
| Spec sin fuente de datos ni estados de venta (1) | Revisión humana contra el dominio |
| Saneamiento sin CR/LF (3 y 4) | Revisión de la IA con entrada concreta y pruebas nuevas |
| Falsos positivos IA-5 e IA-6 (4) | Lectura del código por una persona |
| Nombre del cliente en el CSV (5) | Solo la revisión humana |
| Inyección de fórmulas y formato (5) | Pruebas |
| Uso de `pathlib` y archivo en reportes (5) | Compuerta de arquitectura FF-04 |

Aprendizaje: ninguna compuerta detecta todo; las pruebas son tan buenas como los casos que contienen y la revisión humana sigue siendo necesaria.