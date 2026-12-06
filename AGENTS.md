# AGENTS.md — San Camilo en Línea

## Arquitectura y alcance
El proyecto utiliza un **monolito modular** (ADR-001, Lab 08). El código principal se encuentra en `src/`: `mercados` almacena las reglas comerciales y sus configuraciones, `pedidos` el dominio de pedidos, `despues` el servicio refactorizado y sus puertos/adaptadores, y `antes` el legado de comparación. Los adaptadores aíslan los servicios externos. `fitness/` contiene verificaciones de arquitectura y `agentes/` los agentes y el servidor MCP del Lab 11.

Respeta las fronteras de `.importlinter`: las reglas de `src.mercados` no deben depender de pagos, pedidos ni de `src.antes`; el servicio no debe usar clientes externos directamente. Reutiliza las reglas existentes en `src.mercados.reglas`, `src.mercados.registro` y el dominio, sin duplicarlas en reportes o agentes. Consulta los ADR del proyecto antes de cambiar las interfaces.

## Desarrollo por especificación y TDD
1. Antes de modificar código, leer `specs/<historia>/spec.md`, `plan.md` y `tasks.md`.
2. Trabajar una tarea pequeña de `tasks.md` por vez. Escribir o revisar primero una prueba y demostrar su fallo antes de implementar.
3. Implementar el cambio mínimo para que pase. No alterar pruebas existentes solo para esconder fallos.
4. Utilizar datos ficticios, explicar qué cambió, por qué y qué comprobaciones se ejecutaron.
5. Crear commits pequeños y dejar evidencia de la asistencia de IA en el PR o en los commits.

## Compuertas de calidad
Ejecutar `python calidad/verificar.py src.mercados --pruebas tests/test_fitness.py` para evaluar la línea base del Lab 12. El verificador aplica las compuertas: dependencias aprobadas, pytest, cobertura >=85 %, Ruff, Bandit, Radon (máximo rango B) y detección básica de secretos.

Para las tareas de una historia nueva, usar el módulo y pruebas correspondientes en el comando. Las compuertas deben estar en verde antes de fusionar el PR. Mantener también las fitness functions del Lab 08: `lint-imports` y la suite del repositorio.

## Restricciones
- No incluir tokens, credenciales, datos personales reales ni secretos en código, pruebas, logs o prompts.
- No incorporar dependencias ajenas a `calidad/dependencias_aprobadas.txt` sin revisión explícita.
- No utilizar `shell=True`, `eval`, `exec` ni `pickle` sobre datos externos.
- No conectar servidores MCP de terceros sin auditoría de su catálogo y controles de permisos.
- No realizar cobros reales, descuentos de inventario ni notificaciones externas desde pruebas.
- No fusionar código que el equipo no pueda explicar o que carezca de evidencia de pruebas.
