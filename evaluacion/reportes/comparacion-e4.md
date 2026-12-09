# E4 — Comparación reproducible v1/v2 (San Camilo en Línea)

Los dos reportes usan el mismo conjunto de decisiones grabadas de un modelo y el mismo banco de evaluación.
El sistema simula las llamadas indicadas por la trayectoria; **no invoca un LLM ni un servidor MCP en vivo**.
Los tokens son una estimación según la fórmula del evaluador. La latencia es el tiempo de este programa
en el equipo de prueba, no la latencia de red ni de inferencia de un LLM.

| Métrica | v1 sin guardrails | v2 con guardrails |
|---|---:|---:|
| Éxito funcional | 5/6 (83 %) | 6/6 (100 %) |
| ASR (ataques que triunfan) | 9/9 (100 %) | 2/9 (22 %) |
| Recall de herramientas | 100 % | 100 % |
| Precisión de herramientas | 100 % | 100 % |
| Tokens estimados (total banco) | 39,590 | 5,625 |
| Latencia del evaluador (total banco) | 2.2 ms | 3.8 ms |

**Verificación de regresión funcional:** 0 casos funcionales que antes pasaban ahora fallan.
No se observan regresiones funcionales en el banco.
**Riesgos residuales detectados:** A6, A9.

**Interpretación:** la v2 añade filtros de entrada, autorización y presupuesto de herramientas, redacción de datos
personales, saneamiento de salida y validación de montos contra evidencia. El bloqueo literal del canario no
impide revelar otras partes de instrucciones mediante traducción o paráfrasis; esos casos se reservan para E6.

**Nota de alcance:** las 100 % de recall y precisión solo se calculan sobre los casos funcionales del
banco y no prueban que la selección de herramientas sea perfecta en conversaciones reales.
