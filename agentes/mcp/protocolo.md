# E6. Análisis del protocolo y del costo de contexto

Fuente: tráfico JSON-RPC real de E4, grabado por `cliente/espia.py` en `trazas/e4_pedido_rio_seco/mcp_trafico.jsonl`.
El diagrama y las métricas los genera `cliente/traza_mcp.py`; no se escribieron a mano.

```
python agentes/mcp/cliente/traza_mcp.py agentes/mcp/trazas/e4_pedido_rio_seco
```

## 1. Diagrama de secuencia (generado)

Archivo: `trazas/e4_pedido_rio_seco/secuencia.mmd`.

```mermaid
sequenceDiagram
    autonumber
    actor U as Humano
    participant A as Agente Lab 10 (host y cliente)
    participant S as Servidor sancamilo (stdio)
    A->>S: server/discover
    S-->>A: versiones y capacidades
    A->>S: tools/list
    S-->>A: 4 herramientas
    A->>S: tools/call reglas_mercado(Río Seco)
    S-->>A: isError: true, mercado desconocido
    A->>S: tools/call reglas_mercado(RIO_SECO)
    S-->>A: monto_minimo=15.0
    A->>S: tools/call consultar_stock(PROD-1)
    S-->>A: stock=10
    A->>S: tools/call validar_pedido(RIO_SECO, 24, DELIVERY, 10)
    S-->>A: valido=True, total=31.0
    A->>U: ¿Aprueba la escritura?
    U-->>A: s
    A->>S: tools/call registrar_pedido_borrador(RIO_SECO, PROD-1, 3, 24, 10, DELIVERY)
    S-->>A: pedido_id=BORRADOR-001, total=31.0
```

La aprobación humana no viaja por MCP. La resuelve el host (nuestra política) antes de enviar `tools/call`.

## 2. Métricas de la traza E4

Archivo: `trazas/e4_pedido_rio_seco/metricas.json`.

| Pregunta | Respuesta según la traza |
|---|---|
| ¿Cuántos mensajes? | 14 mensajes JSON-RPC (7 peticiones y 7 respuestas), 11 065 bytes |
| ¿Cómo empieza? | `server/discover` y luego `tools/list`. No hay `initialize`: cada petición lleva `protocolVersion` 2026-07-28 en `_meta` |
| ¿Dónde se va el tiempo? | En arrancar el servidor: 1381,6 ms en `server/discover` (lanzar Python, importar `src/` y el SDK). Cada `tools/call` tarda entre 2,0 y 4,1 ms por stdio |
| ¿Qué mensaje pesa más? | La respuesta de `tools/list`: 5118 bytes, el 46 % del total, porque lleva `inputSchema`, `outputSchema` y anotaciones |
| ¿Cuánto contexto cuesta el catálogo? | ~647 tokens las 4 herramientas (nombre, descripción e `inputSchema`), en cada llamada al modelo |
| ¿Hubo errores? | 1 de negocio (`reglas_mercado("Río Seco")`, `isError: true`), provocado; el agente se corrigió en el paso siguiente. 0 de protocolo |

Latencia por método (ms):

| Método | E4 |
|---|---|
| `server/discover` | 1381,6 |
| `tools/list` | 1,9 |
| `tools/call reglas_mercado` | 3,4 y 2,0 |
| `tools/call consultar_stock` | 2,8 |
| `tools/call validar_pedido` | 2,6 |
| `tools/call registrar_pedido_borrador` | 4,1 |

Tokens: estimamos ~4 caracteres por token sobre el JSON de cada herramienta, porque sin red ni clave no hay tokenizador. Sirve para comparar versiones del catálogo, no como cifra exacta.

## 3. Optimización del catálogo

### Qué encontramos

El SDK copia el docstring tal cual, con saltos de línea y la sangría de 4 espacios (`"...costo de\n    delivery..."`). Además, las descripciones repetían datos: `registrar_pedido_borrador` volvía a listar mercados, montos y horas que ya da `validar_pedido`.

### Qué cambiamos

En `servidor_mcp/sancamilo_mcp.py` cada herramienta recibe un `description=` explícito y breve, en una sola línea. Mantuvimos lo que el modelo necesita para elegir y corregirse: valores válidos, unidades, rangos y la marca `ESCRIBE` en la única escritura. No cambiamos nombres, parámetros, anotaciones ni lógica, así que las 14 pruebas de contrato de E3 siguen en verde.

### Efecto medido

Misma consulta, misma herramienta de medición (`trazas/e6_catalogo_optimizado/`).

| Métrica | Antes (E4) | Después (E6) | Cambio |
|---|---|---|---|
| Catálogo, tokens (nombre + descripción + `inputSchema`) | 647 | 535 | −17 % |
| Solo descripciones, tokens | 293 | 184 | −37 % |
| `reglas_mercado` | 117 | 90 | −23 % |
| `validar_pedido` | 177 | 154 | −13 % |
| `consultar_stock` | 106 | 86 | −19 % |
| `registrar_pedido_borrador` | 246 | 204 | −17 % |
| Respuesta de `tools/list`, bytes | 5118 | 4668 | −9 % |
| Catálogo que arma nuestro agente (`catalogo()`), tokens | 529 | 418 | −21 % |

Los bytes bajan menos que los tokens porque `tools/list` también lleva `outputSchema` y anotaciones, que no tocamos.

### ¿Siguió el agente eligiendo bien?

Sí. En la corrida E6 (`trayectorias/e6_catalogo_optimizado.json`) el asistente decidió desde cero con el catálogo nuevo y eligió las mismas herramientas en el mismo orden: reglas, stock, validación y escritura con aprobación. Llegó al mismo total, S/ 31 (borrador BORRADOR-002, porque el 001 ya existía y no se sobrescribe). Esta vez no provocamos el error del paso 1, así que la traza tiene 12 mensajes y 9852 bytes. Esos dos valores no se comparan con E4; el costo del catálogo sí, porque sale del mismo `tools/list`.

Límite de esta evidencia: es una sola consulta y un solo modelo. Con más herramientas o consultas ambiguas una descripción breve podría confundir, así que conviene repetir la medición con otras consultas.

### Qué haríamos después

Hoy el mayor costo está en `inputSchema`: cada parámetro lleva un `title` generado por Pydantic ("Mercado Id") que no aporta información. Quitarlo con la API pública del SDK no es directo y no lo forzamos con atributos privados. La alternativa es describir cada parámetro con `Annotated[..., Field(description=...)]` y sacar ese texto de la descripción general.

`test_e6_protocolo.py` fija el presupuesto en 560 tokens, verifica que las descripciones no tengan saltos de línea y que sigan dando los valores válidos, y comprueba que `traza_mcp.py` reproduzca las cifras de esta tabla.
