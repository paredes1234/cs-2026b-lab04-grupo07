# Tareas — HU-12: exportar el resumen de ventas de un puesto

Cada tarea corresponde a un cambio pequeño y verificable; no debe alterarse una prueba para hacer que pase un código incorrecto.

- [ ] **T1 — Pruebas primero (ROJO).** Escribir `tests/test_lab12_resumen_ventas.py` con pruebas de los seis escenarios Gherkin: datos pagados, exclusión por estado, aislamiento entre puestos, nombres peligrosos, ausencia de ventas e identificador inválido. Ejecutar pytest y registrar el fallo esperado por ausencia de `src.reportes.resumen_ventas`. **Commit:** `E3-T1: agregar pruebas de HU-12 en rojo`.
- [ ] **T2 — Selección y agrupación (VERDE parcial).** Crear `src/reportes/__init__.py` y `src/reportes/resumen_ventas.py`. Validar `puesto_id`, seleccionar exclusivamente pedidos `PAGADO` y subpedidos del puesto no `RECHAZADO`, agrupar líneas por `Producto.id` y sumar `Decimal` y cantidades. Ejecutar pruebas y compuertas; registrar fallos que todavía correspondan a CSV o saneamiento. **Commit:** `E3-T2: implementar resumen por puesto y estado de pago`.
- [ ] **T3 — Exportación CSV y seguridad (VERDE).** Utilizar `csv.writer`, agregar cabecera y TOTAL, ordenar determinísticamente, formatear con dos decimales, agregar BOM UTF-8 y sanear nombres que puedan interpretarse como fórmulas. Ejecutar las pruebas y revisar casos borde. **Commit:** `E3-T3: exportar CSV seguro del resumen de ventas`.
- [ ] **T4 — Calidad y refactorización.** Ejecutar `calidad/verificar.py` sobre `src.reportes.resumen_ventas` con las pruebas de HU-12. Resolver hallazgos de Ruff/Bandit/Radon, verificar cobertura mínima del 85 % y preservar las pruebas de arquitectura existentes. **Commit:** `E3-T4: verificar calidad del resumen de ventas`.
- [ ] **T5 — Registro de asistencia de IA.** Crear `docs/lab12/sesion-ia.md` con cada prompt utilizado, respuesta resumida y decisión del equipo (aceptada, corregida o rechazada), incluyendo motivos y verificación. **Commit:** `E3-T5: documentar sesion de IA y decisiones del equipo`.

## Evidencias de TDD

| Hito | Evidencia esperada |
|---|---|
| T1 | `pytest` falla por módulo/función todavía inexistente; no hay implementación |
| T2 | Pruebas parciales; se observan fallos pendientes sin cambiar los criterios |
| T3 | Pruebas de los seis escenarios en verde |
| T4 | Siete compuertas evaluadas sobre el módulo nuevo |
| T5 | Prompts, respuestas, correcciones y decisiones registradas |

La tarea E2 se limita a `spec.md`, `plan.md` y `tasks.md`. Las tareas T1–T5 se ejecutarán en E3, en ese orden.
