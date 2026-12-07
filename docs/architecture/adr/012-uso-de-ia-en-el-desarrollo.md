# ADR-012: Política de uso de IA en el desarrollo

- **Estado:** Aceptado (confirmar con el equipo antes de la entrega)
- **Fecha:** 06/12/2026
- **Proyecto:** San Camilo en Línea
- **Alcance:** uso de asistentes y agentes de programación en este repositorio (Lab 12)

## Contexto

En el Lab 12 usamos asistentes de IA para especificar, probar e implementar la HU-12 (exportar el resumen de ventas de un puesto). La evidencia propia mostró que la IA ahorra escritura, pero también que introduce defectos que ninguna compuerta detecta sola:

- La revisión del PR #23 (E4) encontró dos defectos de seguridad del CSV que las pruebas de T1 no cubrían (CR/LF y tabulación antes de una fórmula).
- El borrador con prompt vago (E5) escribía el nombre del cliente en cada fila y recibía una ruta de archivo; Ruff, Bandit, Radon y secretos pasaron, y solo la revisión humana vio la fuga del nombre.
- El PR #23 se fusionó con el CI en verde pero sin ninguna revisión humana registrada.

DORA 2025 y METR 2025 coinciden en que la IA amplifica lo que el equipo ya tiene y que la percepción de velocidad no es una medida.

## Decisión

### 1. Herramientas permitidas
Asistentes con modo agente o chat: Claude Code, GitHub Copilot, ChatGPT y Gemini. Cada PR indica cuál se usó. No se conectan servidores MCP de terceros sin auditoría (ADR-011).

### 2. Qué se delega y qué no
| Se puede delegar (con revisión) | No se delega |
|---|---|
| Borradores de `spec.md`, `plan.md` y `tasks.md` | Aprobar o fusionar un PR |
| Proponer pruebas, que el equipo revisa antes del código | Decidir la arquitectura y redactar la decisión final de un ADR |
| Implementar UNA tarea de `tasks.md` con TDD | Modificar una prueba existente para que pase |
| Revisión automática previa de un PR | Agregar dependencias fuera de `calidad/dependencias_aprobadas.txt` |
| Documentación y bitácoras, verificadas con la salida real | Control de acceso por mercado/puesto (ADR-006), pagos con Yape y manejo de secretos |

### 3. Compuertas obligatorias
Antes de fusionar: las 8 compuertas de `calidad/verificar.py` (dependencias aprobadas, pytest, cobertura ≥ 85 %, Ruff, Bandit, Radon máx. B, secretos y arquitectura con `lint-imports`), el CI en verde y la revisión de otro integrante con `calidad/revision_pr.md`. Ninguna compuerta sustituye a la revisión humana. Se activa la protección de la rama `main` para exigir una aprobación.

### 4. Cómo se indica la asistencia
- Commits: línea final `Asistencia-IA: <herramienta>, <modo>` cuando la IA escribió o modificó código.
- Pull Request: sección "Asistencia de IA" con herramienta, prompt resumido y qué se revisó.
- Las interacciones relevantes se registran en `docs/lab12/bitacora-ia.md`.

### 5. Datos, secretos y licencias
- Solo datos ficticios en prompts, pruebas y ejemplos; nunca DNI, teléfonos ni pedidos reales.
- Ninguna clave, token ni `.env` en código, prompts ni historial de Git.
- No se pega código ajeno sin licencia compatible ni se acepta código cuyo origen no se pueda explicar.

### 6. Responsabilidad
Quien abre el PR y quien lo aprueba responden por el código que entra, lo haya escrito una persona o una IA. La herramienta no es responsable. Si el equipo no puede explicar una línea, no se fusiona.

## Consecuencias
- Más trabajo de especificación y revisión por tarea; a cambio, menos defectos que llegan a `main`.
- La compuerta de arquitectura no ve `open()` (límite conocido de E5); se complementa con revisión humana.
- Esta política se revisa si cambian las herramientas o aparecen defectos nuevos en las compuertas.

## Alternativas consideradas
- **Prohibir la IA:** descartada, el equipo ya la usa y perdería la ayuda en pruebas y documentación.
- **Uso libre sin compuertas ("vibe coding"):** descartada por los resultados de E5.
