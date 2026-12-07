# E4 - Revisión del Pull Request de la HU-12

PR revisado: #23 `lab12/e1-e3-fabricio` (E1-E3, resumen de ventas por puesto), fusionado en `main` el 06/12/2026 con los tres checks del CI en verde (`compuertas`, `arquitectura`, `evals`).
Revisión automática: Claude Code (Opus 5.5, modo agente) sobre el diff del PR, el 06/12/2026.
Revisión humana: Cristhian Bravo, con `calidad/revision_pr.md`.

El PR se fusionó sin ninguna revisión registrada en GitHub (`reviews: []`), por eso esta revisión se hizo después de la fusión y las correcciones van en un PR nuevo (`lab12/e4-e6-cristhian`).

## 1. Revisión de la IA

Prompt: "Revisa el diff del PR #23 contra specs/hu-12/spec.md y AGENTS.md. Busca errores de seguridad, casos borde sin prueba y reglas duplicadas. Cada hallazgo debe venir con una entrada concreta que lo demuestre."

| # | Hallazgo | Evidencia | Estado |
|---|---|---|---|
| IA-1 | `_nombre_seguro` no sanea un nombre que empieza con CR o LF antes de `=`, `+`, `-` o `@`, ni una tabulación inicial sin fórmula. OWASP pide prefijar también las celdas que empiezan con tabulación o retorno de carro. | `_nombre_seguro("\r=1+1")` devolvía `"\r=1+1"` sin apóstrofo. | Confirmado y corregido |
| IA-2 | Con `lineterminator="\n"`, `csv.writer` de Python 3.10 no cita un CR dentro del nombre, así la fila se parte al abrir el CSV. Python 3.13 sí lo cita, el resultado depende de la versión. | Nombre `"a\rb"` en 3.10 da `...;a\rb;1;1.00` sin comillas, en 3.13 da `"a\rb"`. | Confirmado y corregido |
| IA-3 | `src.reportes` no tiene contrato en `.importlinter`. El plan dice que el módulo es de solo lectura, pero nada impide que importe `src.despues` o `src.antes`. | `.importlinter` solo tiene FF-01 a FF-03. | Aceptado, se agrega FF-04 en E5 |
| IA-4 | En `docs/lab12/sesion-ia.md` las decisiones quedan condicionadas ("aceptar si...") y en `tasks.md` ninguna tarea está marcada. | Interacciones 1 a 4 de `sesion-ia.md`. | Se informa al autor |
| IA-5 | Si dos líneas tienen el mismo `Producto.id` con nombres distintos, el CSV usa el primer nombre. | `_agrupar_ventas`, tupla `acumulados.get(...)`. | Falso positivo |
| IA-6 | `calidad/verificar.py` usa `subprocess`, Bandit lo marcaría (B404, B603). | Importación en la línea 18. | Falso positivo |
| IA-7 | Las pruebas de T1 solo usan subpedidos `RECIBIDO` y `RECHAZADO`. Las ventas `LISTO`, `RECOGIDO` y `ENTREGADO` no tienen prueba. | Con el filtro cambiado a "solo `RECIBIDO`" las 24 pruebas de T1 siguen pasando. | Confirmado, se agrega prueba |

IA-5 es falso positivo porque el nombre sale del mismo `Producto` del catálogo, el id no se repite con otro nombre dentro del dominio. IA-6 también, puesto que las órdenes se arman como lista sin `shell=True` y `verificar.py` no es parte del módulo evaluado.

IA-7 salió en una segunda pasada de la IA, cuando se le pidió probar mutaciones simples del filtro de estados contra las pruebas de T1.

## 2. Revisión humana

| Punto de `calidad/revision_pr.md` | Evidencia revisada | Resultado |
|---|---|---|
| El cambio corresponde a una tarea de `spec.md` y `tasks.md` | Commits E3-T1 a E3-T5, uno por tarea | Cumple |
| Las pruebas se escribieron primero y se registró el rojo | `1ca9db1` (pruebas) es anterior a `e123275` (código) | Cumple |
| Reutiliza reglas sin duplicarlas | Usa `LineaPedido.calcular_subtotal()` y los estados del dominio | Cumple |
| Respeta las fronteras de `.importlinter` | `lint-imports`: 3 contratos KEPT, pero no hay contrato para `src.reportes` (IA-3) | Cumple con observación, falta contrato para `src.reportes` (se agrega FF-04) |
| Dependencias en la lista aprobada | Compuerta de dependencias, 7 importaciones reconocidas | Cumple |
| Sin secretos, datos reales ni comandos inseguros | Bandit y compuerta de secretos sin hallazgos, datos ficticios en las pruebas | Cumple |
| Cobertura y compuertas en verde | 7/7 compuertas, cobertura 100 %, CC máxima 8 (B) | Cumple, aunque las pruebas no cubren todos los estados del subpedido (IA-7) |
| El equipo puede explicar el cambio y documenta la IA | `sesion-ia.md` nombra a ChatGPT como asistente | Cumple con observación, `tasks.md` sin marcar y decisiones condicionadas en `sesion-ia.md` (IA-4) |
| Revisión humana antes de fusionar | El PR se fusionó sin revisión registrada | No cumple |

Hallazgos propios del revisor humano: el PR #23 se fusionó sin ninguna revisión registrada, cosa que la lista de `calidad/revision_pr.md` pide y que la IA no reportó como hallazgo. Revisé la evidencia de cada punto en el historial de git (commits E3-T1 a E3-T5, pruebas a las 17:25 y código a las 17:32). También reproduje IA-7: con el filtro cambiado a "solo `RECIBIDO`" la prueba nueva falla en `LISTO`, `RECOGIDO` y `ENTREGADO` (3 fallan, 35 pasan) y vuelve a pasar al restaurar el código.

## 3. Comparación

La IA encontró los dos defectos de seguridad del CSV (IA-1 e IA-2), que la lista de verificación no pide revisar de forma explícita, mientras que la lista sí detecta el problema de proceso, la fusión sin revisión. La IA dio dos falsos positivos (IA-5 e IA-6), que se descartaron leyendo el dominio y el verificador. Ninguna compuerta detectó IA-1, IA-2 ni IA-7. La cobertura daba 100 %, pero cubrir una línea no es probar todos sus casos, y el hueco de IA-7 solo apareció al mutar el código. En resumen, la IA sirvió para buscar casos borde y la lista humana para revisar el proceso, y ninguna de las dos bastaba sola.

## 4. Correcciones aplicadas

| Commit | Cambio |
|---|---|
| `987903c` | `tests/test_lab12_revision_e4.py` con 10 casos, 7 en rojo antes de corregir |
| `c6c2ad6` | `_nombre_seguro` normaliza CR a LF y prefija tabulación o salto inicial, el workflow corre también la prueba nueva |
| IA-7 | `test_subpedido_no_rechazado_cuenta_como_venta` con los cuatro estados no rechazados. Pasa con el código actual y falla con el filtro mutado |
| E5 | Contrato FF-04 para `src.reportes` y compuerta de arquitectura en `verificar.py` (IA-3) |

Tras la corrección, la suite completa da 159 pruebas aprobadas y las compuertas de `src.reportes.resumen_ventas` siguen en 7/7 con 34 pruebas y cobertura 100 %. Las pruebas de T1 no se modificaron. El PR de estas correcciones se fusiona solo con el CI en verde y la revisión de otro integrante.
