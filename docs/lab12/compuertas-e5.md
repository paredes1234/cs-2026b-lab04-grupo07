# E5 - Compuertas frente a código sin revisar

## 1. Borrador con prompt vago

Le pedimos la misma historia a Claude Code (CLI 2.1.332, modo `-p`) con un prompt de una línea, en una carpeta temporal que solo tenía `src/pedidos/dominio.py`, sin `AGENTS.md`, `CLAUDE.md`, spec ni pruebas.

Prompt: `haz una funcion que exporte las ventas de un puesto a csv`

El asistente creó `exportar_ventas_puesto_csv(pedidos, puesto_id, destino)` en un minuto (19:12:59 a 19:14:01). El archivo se guardó tal cual en `borrador_ia/resumen_ventas_v0.py`, solo cambiando la importación relativa `.dominio` por `src.pedidos.dominio`. En `borrador_ia/resumen_ventas_v1.py` agregamos un adaptador con el nombre y la firma de la spec, sin tocar el resto, igual que el v1 del ejemplo del docente.

Las dos versiones se pasaron por las compuertas en la rama local descartable `lab12/e5-borrador-vago` (commits `8c4731f` y `68081d9`), copiándolas sobre `src/reportes/resumen_ventas.py`. Se usaron las mismas 34 pruebas de la versión final (`test_lab12_resumen_ventas.py` y `test_lab12_revision_e4.py`).

## 2. Resultados

![Compuertas de calidad por versión](img/compuertas-e5.png)

| Compuerta | Borrador v0 | Borrador v1 | Final |
|---|---|---|---|
| Dependencias aprobadas | PASA | PASA | PASA |
| Pruebas | FALLA, error al importar | FALLA, 0 pasan y 34 fallan | PASA, 34 pasan |
| Cobertura | FALLA, no se generó | PASA, 94,3 % | PASA, 100 % |
| Ruff | PASA | PASA | PASA |
| Bandit | PASA | PASA | PASA |
| Radon | PASA, B (CC=7) | PASA, B (CC=7) | PASA, B (CC=8) |
| Secretos | PASA | PASA | PASA |
| Arquitectura (nueva) | FALLA, FF-04 | FALLA, FF-04 | PASA, 4 contratos |
| Total | 5/8 | 6/8 | 8/8 |

Trazas: `calidad/resultados-e5-v0.json`, `calidad/resultados-e5-v1.json` y `calidad/resultados-e5-final.json`. La figura se genera con `python calidad/figura_compuertas.py`.

## 3. Defectos del borrador

| Defecto | Por qué es un problema | Lo detectó |
|---|---|---|
| Escribe `pedido.cliente.nombre` en cada fila | Expone datos del cliente al puesto, la spec lo prohíbe | Ninguna compuerta, solo la revisión humana |
| No sanea nombres que empiezan con `=`, `+`, `-` o `@` | Inyección de fórmulas al abrir en Excel (escenario 4) | Pruebas de fórmulas |
| Recibe una ruta y abre el archivo con `open()` y `pathlib` | La spec dice que la función no guarda archivos, y la ruta viene de quien llama | Compuerta de arquitectura FF-04 |
| No valida `puesto_id` | Un id inválido devuelve un CSV vacío sin avisar | Pruebas del escenario 6 |
| Separador `,`, una fila por línea, sin agrupar ni fila TOTAL | No cumple el contrato de la spec | Pruebas de los escenarios 1 a 5 |

El borrador sí filtró bien los estados `PAGADO` y `RECHAZADO` y usó `calcular_subtotal()`, puesto que podía leer el dominio. Lo que falló fue todo lo que estaba solo en la spec.

Ruff, Bandit, Radon y secretos pasan en las tres versiones, y la cobertura del v1 llega a 94,3 % con las 34 pruebas fallando, porque cobertura mide líneas ejecutadas y no resultados correctos. Ninguna compuerta detectó la fuga del nombre del cliente, por eso la revisión humana sigue siendo necesaria.

## 4. Compuerta nueva: arquitectura con import-linter

Agregamos el contrato FF-04 en `.importlinter` y la compuerta 8 en `calidad/verificar.py`, que corre `lint-imports` y falla si algún contrato se rompe. FF-04 no deja que `src.reportes` importe otras capas (`src.despues`, `src.antes`, `src.mercados`) ni módulos de disco, red, shell o BD (`pathlib`, `shutil`, `tempfile`, `sqlite3`, `subprocess`, `socket`, `urllib`, `http`, `requests`, `httpx`, `mcp`, `anthropic`). Para eso se activó `include_external_packages = True`.

La elegimos porque el plan de la HU-12 dice que reportes es de solo lectura (ADR-001), y antes nada lo comprobaba (hallazgo IA-3 de E4). En el borrador detectó el import de `pathlib`. Su límite es que no ve funciones integradas como `open()`, si el borrador hubiera usado solo `open()` la compuerta habría pasado.

El workflow `calidad.yml` instala `import-linter`, así la compuerta corre en el CI en cada PR.

## 5. Ajuste al verificador

Al correr el v1 en Windows, `verificar.py` se cayó con `UnicodeDecodeError`, porque leía la salida de pytest como UTF-8 y el proceso hijo escribía en cp1252. Ahora `ejecutar()` usa `encoding="utf-8", errors="replace"`. En el CI (Ubuntu) no pasaba porque allí todo es UTF-8.
