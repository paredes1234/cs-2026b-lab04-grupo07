# E3 — Registro de asistencia de IA (HU-12)

## Contexto

- Historia: exportar resumen CSV de ventas pagadas de un puesto de San Camilo en Línea.
- Asistente: ChatGPT (asistencia en elaboración de pruebas y código). Se incorporaron además
  instrucciones reutilizables para Copilot y Claude Code; su presencia no significa que se
  hayan ejecutado con esas herramientas.
- Fuente de criterios: `specs/hu-12/spec.md`, `plan.md`, `tasks.md`, `AGENTS.md`.
- Entorno del estudiante para repetir verificaciones: CachyOS, Python del `.venv`.
- **Decisiones definitivas del equipo:** deben confirmarse tras revisar los diffs y los
  resultados obtenidos en la máquina del estudiante. Aquí se documentan las propuestas,
  las verificaciones de preparación y su evaluación técnica, no aprobaciones inventadas.

## Interacción 1 — T1: definir pruebas antes del código

**Prompt:** «Escribe pruebas pytest para los seis escenarios Gherkin de `specs/hu-12/spec.md`.
Utiliza `src.pedidos.dominio`, valores `Decimal` y UUID, sin crear el módulo de reportes.
Comprueba que las pruebas se recopilan y fallan por ausencia de implementación».

**Respuesta resumida:** pruebas para ventas pagadas, estados excluidos, aislamiento,
nombres que parecen fórmulas, CSV especial, puesto vacío, UUID inválido, orden, precisión
monetaria y uso de un iterable. El módulo se importa dentro de una fixture, para que
pytest pueda recopilar los casos antes de producir el error esperado.

**Evaluación:** aceptar para T1 *si* el equipo confirma el fallo por
`ModuleNotFoundError: No module named 'src.reportes'`. Las pruebas no se deben modificar
para obtener verde artificialmente.

## Interacción 2 — T2: selección y agrupación por puesto

**Prompt para `implementar-tarea`:** «T2. Añade el módulo de reportes y reutiliza
`LineaPedido.calcular_subtotal()` para acumular exclusivamente subpedidos del puesto de
pedidos PAGADO y no rechazados; valida el UUID. No cambies las pruebas de T1».

**Respuesta resumida:** propuesta de `_agrupar_ventas()` con importes `Decimal` y
selección de `Pedido.pedidos_puesto`. La versión intermedia genera CSV básico para hacer
visibles avances de las pruebas, pero todavía no ordena ni sanea los nombres.

**Evaluación:** aceptar como implementación **parcial** si las pruebas de negocio pasan.
Mantener documentados los fallos de CSV pendientes para T3, sin ocultarlos.

## Interacción 3 — T3: seguridad y formato CSV

**Prompt para `implementar-tarea`:** «T3. Completa el CSV con BOM, `csv.writer`, orden
por importe/nombre/ID, totales y saneamiento de los nombres peligrosos = + - @, incluso
precedidos por espacios o tabulaciones. Mantén los importes Decimal».

**Respuesta resumida:** se añadió `_nombre_seguro()` y la ordenación determinista. Los
nombres potencialmente interpretables como fórmulas reciben apóstrofo inicial; los
separadores, comillas y saltos de línea se serializan mediante `csv.writer`.

**Evaluación:** aceptar si la suite completa queda en verde y no aparecen modificaciones
de pruebas. Cualquier caso de seguridad fallido debe corregirse en la implementación.

## Interacción 4 — T4: compuertas automáticas

**Prompt para `implementar-tarea`:** «T4. Ejecuta las siete compuertas sobre
`src.reportes.resumen_ventas`, comprueba las pruebas existentes de arquitectura y añade
la verificación del módulo de reportes al workflow, sin quitar la de E1».

**Respuesta resumida:** se extendió `.github/workflows/calidad.yml` para verificar ambos
módulos en un pull request. Se utiliza el `verificar.py` corregido en E1.

**Evaluación:** no considerar la CI aprobada hasta ver las ejecuciones reales de pytest,
Ruff, Bandit, Radon y GitHub Actions. Registrar sus salidas en `calidad-e3.md`.

## Interacción 5 — Documentación y revisión humana

**Prompt:** «Resume la secuencia rojo → verde, qué reglas del dominio fueron reutilizadas,
qué pruebas protegen de inyección CSV y qué debe revisar una persona antes del PR».

**Respuesta resumida:** se prepararon las evidencias por tarea, se conservaron commits
separados y se señalaron como revisión necesaria los criterios de aceptación, las
salidas del verificador y el aislamiento por puesto.

**Evaluación:** registrar como **propuesta pendiente de validación humana**; un integrante
revisor debe contrastar el diff, la salida del CI y el comportamiento del caso de uso.

## Resultados de preparación y comprobación por el equipo

En una copia del repositorio proporcionado para este trabajo, con Python 3.13 y
pytest 9.0.2, se obtuvieron los siguientes resultados **reproducibles**:

| Fase | Resultado en copia de preparación |
|---|---|
| T1 sin implementación | 24 errores esperados de `ModuleNotFoundError` tras recopilar los 24 casos |
| T2 parcial | 16 pruebas aprobadas, 8 fallidas (nombres peligrosos y ordenación) |
| T3 completa | 24 pruebas aprobadas |
| Regresión tras T3 | 33 pruebas aprobadas (24 de HU-12 y 9 `test_fitness.py`) |
| Cobertura de HU-12 tras T3 | 100 % sobre `src.reportes.resumen_ventas` (40 sentencias medidas) |

En el entorno de preparación no se pudo instalar Ruff, Bandit y Radon por falta
de conexión al índice de paquetes. **Sus resultados y el estado de CI deben
confirmarse en CachyOS/GitHub; no están marcados como aprobados aquí.**

## Evidencias registradas por el estudiante

| Hito | Resultado en CachyOS (completar al ejecutar) |
|---|---|
| T1 rojo | Pendiente de registrar |
| T2 parcial y compuertas | Pendiente de registrar |
| T3 verde y compuertas | Pendiente de registrar |
| T4 compuertas y regresión | Pendiente de registrar |
| Revisión en GitHub Actions | Pendiente de registrar |

Se usan exclusivamente datos ficticios en las pruebas. Ningún secreto ni dato real del
cliente se incluye en los prompts o en la implementación.
