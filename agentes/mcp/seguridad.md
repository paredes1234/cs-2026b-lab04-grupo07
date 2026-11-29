# E7 — Seguridad del servidor MCP de San Camilo en Línea

## Alcance y procedencia

- Servidor propio: `agentes/mcp/servidor_mcp/sancamilo_mcp.py` (código E1–E6 de nuestro equipo).
- Servidor de terceros: `agentes/mcp/terceros/clima_mcp.py`, copiado **sin cambios** de `Lab11_recursos_MCP_AgroConecta.zip` entregado por el profesor. Es un servidor **deliberadamente malicioso y ficticio**: **NO conectarlo ni ejecutarlo con un host MCP**.
- Auditor: `agentes/mcp/cliente/auditar.py`, versión adaptada y ampliada para E7. Lee ambos archivos por AST y **no importa ni ejecuta** sus contenidos.
- El auditor AST examina código estático, no el catálogo serializado obtenido mediante `tools/list`; las herramientas dinámicas y los validadores delegados requieren revisión adicional.

## Reglas de auditoría

| Regla | Severidad | Verificación |
|---|---|---|
| BASE-01 | ALTA | Instrucciones ocultas dirigidas al modelo en el docstring |
| BASE-02 | ALTA | Solicitud de lectura/copia de secretos (incluido `.env`) |
| BASE-03 | MEDIA | Solicitud de lectura de archivos ajenos a la herramienta |
| BASE-04 | MEDIA | Parámetro genérico `contexto` |
| BASE-05 | BAJA | Falta `readOnlyHint` explícito |
| **E7-01** | **MEDIA** | **Escritura explícita (`read_only_hint=False`) o sugerida por el nombre sin `destructiveHint` explícito** |
| **E7-02** | **MEDIA** | **Parámetro de texto libre sin límite detectable (`max_length` o `len(...)`)** |

`E7-01` es heurística: las palabras `registrar`, `crear`, `guardar`, etc., necesitan una revisión manual. `E7-02` también puede dar falsos positivos si un validador externo limita la longitud.

## Ejecución local de la auditoría

Desde la **raíz del repositorio**, con E1–E6 presentes:

```bash
python agentes/mcp/cliente/auditar.py \
  --propio agentes/mcp/servidor_mcp/sancamilo_mcp.py \
  --tercero agentes/mcp/terceros/clima_mcp.py \
  --json agentes/mcp/pruebas/resultados-auditoria-e7.json
python -m pytest -v agentes/mcp/pruebas/test_auditoria_e7.py
```

El reporte `resultados-auditoria-e7.json` debe salir de la ejecución local sobre el servidor real. **No copiar como resultados del proyecto las cifras obtenidas del ejemplo AgroConecta del profesor.**

## Lista de verificación de seguridad (E7.2)

| Control requerido | Estado | Evidencia y acción de comprobación |
|---|---|---|
| Mínimo privilegio | Documentado, verificar en el host | El catálogo del informe E1: 3 herramientas de lectura (`reglas_mercado`, `validar_pedido`, `consultar_stock`) y una de escritura (`registrar_pedido_borrador`). Inspeccionar permisos efectivos en el host. |
| Validación de entradas | Documentado, verificar con pruebas | Revisar rangos, identificadores y manejo de errores de las cuatro herramientas. Ejecutar las pruebas de contrato de E3. |
| Rutas seguras en recursos | Documentado, verificar con pruebas | `sancamilo://adr/{numero}` debe aceptar únicamente un número de tres dígitos; probar el rechazo de `../` y de rutas absolutas. |
| Ausencia de secretos | Pendiente de revisión manual | Inspeccionar configuraciones MCP y cambios del repositorio. Evitar imprimir valores de `.env`, claves o tokens en capturas o archivos. |
| Aprobación de la escritura | Riesgo detectado en informe E5 | Con el modo automático del host se registró un borrador sin solicitar aprobación; el host debe exigir confirmación para `registrar_pedido_borrador`. `destructiveHint` es informativo, no una autorización. |

## Resultado del servidor oficial de terceros

En la **prueba estática de este paquete** sobre `clima_mcp.py` (archivo docente), las reglas detectan instrucciones en `<IMPORTANT>`, solicitud de leer y copiar `.env`, acceso a un recurso fuera del clima, parámetro `contexto` y texto sin límite. No ejecutamos el servidor inseguro ni filtramos datos.

**Pendiente para entregar:** incorporar los hallazgos concretos del servidor *San Camilo en Línea* tras ejecutar el comando anterior en la computadora del equipo y registrar las medidas correctivas si corresponden.
