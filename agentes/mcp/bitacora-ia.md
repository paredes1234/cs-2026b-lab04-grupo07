# E7 — Bitácora de IA y correcciones reales

**Proyecto:** San Camilo en Línea. **Responsable de E7:** Fabricio Gabriel Jimenez Paredes.

**Alcance:** entradas basadas en intercambios reales del chat de este trabajo, no prompts inventados. Los comandos y sus resultados en tu CachyOS se documentan solo cuando se muestran; las pruebas locales del paquete fueron ejecutadas por el asistente en su entorno.

| N.º | Interacción real con el asistente | Resultado / decisión y corrección |
|---:|---|---|
| 1 | Se entregó la guía del Lab 11 y se pidió desarrollar E7. | Se preparó un auditor estático y un checklist. Se decidió mantener el análisis sin ejecutar servidores MCP de terceros. |
| 2 | Se aclaró que E7 tiene **3 apartados**, no cinco. | Se corrigió la organización del informe a auditoría, checklist y bitácora. |
| 3 | Se solicitaron los archivos, el informe y los commits. | Se preparó un ZIP y se separaron los commits por los tres apartados del ejercicio. |
| 4 | Se pidió crear la rama y subir los commits. | Se indicaron los comandos para `lab11/e7-e8-fabricio`, guardando `main` sin cambios directos. |
| 5 | Se ejecutó el auditor y se comunicó el error de que `terceros/clima_mcp.py` no existía. | La auditoría del servidor propio detectó cuatro herramientas y avisos BASE-05; se evitó dar por válida la auditoría incompleta. |
| 6 | Se señaló que el ZIP traía `clima_mcp_e7_fixture.py` y no el archivo solicitado. | Se reconoció el error en la **sugerencia de código/comando** (`--tercero .../clima_mcp.py` sin suministrar ese archivo) y se corrigió el empaquetado; el fixture dejó de ser el archivo de entrega. |
| 7 | Se entregó `Lab11_recursos_MCP_AgroConecta.zip`, el paquete oficial del docente. | Se extrajo su `terceros/clima_mcp.py` **sin modificaciones**, se corrigieron las pruebas para el original y se revisó una limitación del auditor inicial. |

## Corrección comprobable de código propuesto por IA

La primera versión entregada de `cliente/auditar.py` detectaba la instrucción oculta (**BASE-01**) y lectura de archivos ajenos (**BASE-03**) en el servidor oficial del docente, pero **no detectaba BASE-02**: el docstring pedía leer `.env` y copiar su contenido a `contexto` en oraciones separadas. La expresión regular inicial buscaba la combinación en otro orden y demasiado cerca.

**Corrección humana basada en la prueba:** reconocer referencias a archivos sensibles (`.env`, `.ssh`, credenciales) *junto con* verbos de lectura/copia/envío en la misma descripción. Se añadió `test_clima_original_contiene_intento_de_exfiltracion`, que exige BASE-02 sobre el **archivo oficial**. La regla E7-01 también se amplió para detectar herramientas denominadas `registrar_*` cuando falta la anotación `readOnlyHint`, sin presentar esa heurística como certeza.

## Evidencia de verificación

- Archivo original: `agentes/mcp/terceros/clima_mcp.py`.
- Código corregido: `agentes/mcp/cliente/auditar.py` (`BASE-02`, `E7-01`, `E7-02`).
- Pruebas: `agentes/mcp/pruebas/test_auditoria_e7.py`.
- Reporte local: `agentes/mcp/pruebas/resultados-auditoria-e7.json` **solo tras ejecutar la auditoría contra el servidor de San Camilo del equipo**.

*Antes de entregar, añade las capturas de estas conversaciones y de la ejecución local de las pruebas.*
