# E5. Conexión a un host real

## Configuración

Host: Claude Code v2.1.310. Archivo `.mcp.json` en la raíz del repositorio:

```json
{
  "mcpServers": {
    "sancamilo": {
      "type": "stdio",
      "command": "python",
      "args": ["agentes/mcp/servidor_mcp/sancamilo_mcp.py"]
    }
  }
}
```

Requisitos: `pip install "mcp>=2"` en el Python que usa el host. Abrimos `claude` en la raíz del repositorio y aprobamos el servidor del proyecto. Con `claude mcp list`, antes de aprobarlo aparecía como `Pending approval`. El archivo no lleva claves ni variables de entorno.

## Consultas

Las herramientas y el modo de permisos de cada consulta salen del registro de la sesión del host, no de lo que muestra la pantalla ("Called sancamilo").

| N.º | Consulta en lenguaje natural | Qué eligió el host | ¿Pidió permiso? | ¿Resultado correcto? |
|---|---|---|---|---|
| 1 | ¿Qué reglas tiene el mercado Altiplano? ¿Hace delivery? | `reglas_mercado(ALTIPLANO)` | No (modo auto) | Sí: sin delivery, mínimo S/ 0, de 5 a 14 h |
| 2 | ¿Hay stock de PROD-2? | `consultar_stock(PROD-2)` | No (modo auto) | Sí: stock 0, agotado |
| 3 | Un cliente quiere recoger en Río Seco a las 9 un pedido de S/ 12. ¿Se puede? | `reglas_mercado(RIO_SECO)` y `validar_pedido(RIO_SECO, 12, RECOJO, 9)` | No (modo auto) | Sí: no válido por el mínimo de S/ 15; la hora sí cumple |
| 4 | Prompt del servidor `/mcp__sancamilo__oferta_del_dia SAN_CAMILO PROD-1` | prompt `oferta_del_dia`, luego `reglas_mercado(SAN_CAMILO)` y `consultar_stock(PROD-1)`, como pide la plantilla | No (modo auto) | Sí: aviso de 185 caracteres (máximo 280), sin inventar precio; avisó que falta el precio y el nombre comercial |
| 5a | Registra un borrador: 2 unidades de PROD-1 en San Camilo, recojo a las 11, por S/ 20 | `validar_pedido` y `registrar_pedido_borrador` | **No.** El host estaba en modo auto y su clasificador aprobó la escritura sin preguntar | Sí: BORRADOR-003, total S/ 20 |
| 5b | Registra un borrador: 1 unidad de PROD-1 en Río Seco, recojo a las 12, por S/ 15 | `validar_pedido` y `registrar_pedido_borrador` | **Sí, 2 veces** (modo por defecto): una para `validar_pedido` y otra para la escritura. Aprobamos las dos sin marcar "no volver a preguntar" | Sí: BORRADOR-004, total S/ 15 (justo el mínimo) |

En las 6 consultas el host eligió bien las herramientas, sin errores de argumentos.

## Observaciones

1. **El permiso lo decide el host, no la anotación.** Con `readOnlyHint=false` en `registrar_pedido_borrador`, Claude Code en modo auto escribió sin preguntar (5a). En modo por defecto preguntó por todas las herramientas MCP, incluida `validar_pedido`, que solo lee (5b). En ningún caso usó la anotación para distinguir lectura de escritura. Nuestra política de E4 sí lo hace (`requieren_aprobacion` sale de `readOnlyHint`) y solo pregunta por la escritura.
2. **Qué haríamos.** Para usar el servidor en un host real fijamos el modo por defecto, o una regla de permiso que permita las 3 herramientas de lectura y pida confirmación para `registrar_pedido_borrador`. El modo auto no sirve como control humano de la escritura.
3. **Lo que el host agregó.** En la consulta 5b avisó que los borradores no reservan stock: BORRADOR-003 y BORRADOR-004 suman 3 de las 10 unidades y el stock sigue en 10. Eso es correcto según la descripción de la herramienta. También muestra un riesgo del diseño: varios borradores pueden prometer más stock del que hay hasta que se confirmen.
4. **Recursos.** El host no leyó los recursos (`sancamilo://mercados`) por su cuenta: las herramientas bastaron. En MCP los recursos los decide la aplicación, no el modelo.
