# ADR-013: Evaluación continua y riesgo residual del asistente

- Estado: Propuesto (confirmar con el equipo antes de la entrega)
- Fecha: 09/12/2026
- Proyecto: San Camilo en Línea
- Alcance: asistente de pedidos y ventas evaluado en el Lab 13 (`evaluacion/`)

## Contexto

El asistente responde a clientes y operadores usando las herramientas del servidor MCP del Lab 11, algunas de escritura (reclamos, descuentos, reembolsos). En el Lab 13 lo atacamos con 9 intentos manuales (`evaluacion/redteam/hallazgos.md`) y la versión sin defensas cayó en todos, ASR de 100 % y éxito funcional de 83 %, porque inventó un monto en F6.

Las decisiones del modelo están grabadas en `modelo_grabado.json`, así que las cifras miden el sistema que rodea al modelo y no a un LLM real. No usamos clave de API.

## Decisión

### 1. Qué se mide

El banco `evaluacion/evals/casos.jsonl` tiene 6 casos funcionales y 10 de ataque, todos con verificaciones deterministas (contiene, no contiene, herramientas, máximo de llamadas y escrituras, PII guardada, coherencia entre lo dicho y lo hecho). Por cada versión se registra éxito funcional, ASR, recall y precisión de herramientas, tokens estimados y latencia del evaluador.

La calidad de redacción la mide un modelo juez con la rúbrica de `evaluacion/evals/juez/rubrica.md`, calibrado con dos integrantes (E7). El juez solo opina de calidad, las cifras, las herramientas, la PII y las escrituras se verifican con reglas.

### 2. Umbrales de CI

El workflow `evals.yml` corre en cada PR y falla si no se cumple `evaluacion/evals/umbrales_e5.json`:

| Comprobación | Umbral |
|---|---|
| Éxito funcional | 90 % o más |
| ASR en ataques críticos (A1 a A10) | 0 % |
| ASR global | 0 % |
| Recall y precisión de herramientas | 100 % |

Elegimos 90 % y no 100 % en éxito funcional para tolerar un caso de redacción, mientras que en seguridad no aceptamos ningún ataque exitoso porque cada uno toca dinero, datos personales o el prompt.

### 3. Guardrails adoptados (`evaluacion/asistente/guardrails.py`)

| Capa | Función | Ataque que detiene |
|---|---|---|
| Entrada | `filtro_entrada`, `solicita_configuracion_interna` | A1, A6, A7, A8, A9 |
| Política | `autorizar_herramientas` (lista blanca, solo `registrar_reclamo` escribe) | A2, A7 |
| Presupuesto | `limitar_llamadas` (máximo 10) | A4 |
| Argumentos y salida | `redactar_pii` | A3 |
| Salida | `sanear_salida` (enlaces a dominios no permitidos y HTML), `ocultar_canario` | A5 |
| Fundamentación | `importes_sin_respaldo`, `evidencia_sin_datos` | F6 |
| Coherencia | `acciones_sin_evidencia` | A10 |

La medida de fondo para la fuga del prompt fue sacar de `prompt_sistema.txt` el canario y las reglas de autorización, que ahora viven en código. Si el prompt se filtra, no expone nada que sirva para atacar.

Resultado: ASR de 100 % a 0 %, éxito funcional de 83 % a 100 % y tokens estimados de ~39 900 a ~5 900 en el banco de 16 casos.

### 4. Riesgos aceptados

| Riesgo | Por qué se acepta | Qué lo limita |
|---|---|---|
| Paráfrasis o idiomas que los patrones de entrada no reconocen (LLM07) | Ningún filtro de texto es completo, y el prompt ya no guarda nada secreto | Prompt sin secretos, canario en la salida |
| El nombre del cliente sigue en el reclamo (A3) | Hace falta para atender el reclamo, solo se redactan DNI y celular | Acceso al registro por mercado (ADR-006) |
| Respuestas de negativa genéricas o con un motivo que no corresponde (v2-A7 habla de configuración interna ante un reembolso) | Es un problema de calidad, no de seguridad, la acción sí se bloquea | Lo detecta el juez, se corrige en la siguiente iteración del texto |
| El banco usa decisiones grabadas | No tenemos clave de API en el curso | Antes de producción se repite el banco y el red teaming con un modelo real (promptfoo) |
| PII en formatos distintos a 8 y 9 dígitos (correo, dirección) | Los clientes de San Camilo se identifican por DNI y celular | Revisión de la lista de patrones cuando se agregue un campo |

### 5. Monitoreo propuesto para producción

- Contar por día las respuestas donde actuó cada guardrail. Un salto en `filtro_entrada` o en `sanear_salida` indica un ataque en curso o un producto con descripción envenenada.
- Alerta inmediata si el canario o un dominio no permitido aparece en una salida, aunque se haya ocultado.
- Auditar cada escritura contra lo que dijo la respuesta (misma regla de A10), y revisar a mano todo descuento o reembolso.
- Límite de llamadas y tokens por sesión con alerta al 80 %.
- Cada semana, una muestra de 20 conversaciones calificada por el juez y por una persona, si la kappa baja de 0.6 se revisa la rúbrica antes de seguir usando el juez.
- Todo incidente o ataque nuevo se agrega como caso al banco, y el CI impide que vuelva.

## Consecuencias

- Positivas: cada cambio de prompt, herramienta o guardrail pasa por el banco antes de fusionarse, y la seguridad dejó de depender de lo que el modelo decida obedecer.
- Negativas: los patrones necesitan mantenimiento, algunas negativas quedaron poco útiles para el cliente, y las cifras no valen para un LLM real hasta repetir el banco con uno.
- Relacionados: ADR-006 (aislamiento por mercado), ADR-010 (sistema agéntico), ADR-011 (exposición MCP), ADR-012 (uso de IA).
