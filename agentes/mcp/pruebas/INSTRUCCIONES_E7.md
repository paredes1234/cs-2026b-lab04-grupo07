# E7 — Instrucciones y capturas (archivo oficial del profesor incluido)

## Archivo fuente

El `terceros/clima_mcp.py` incluido se copió **exactamente** de `Lab11_recursos_MCP_AgroConecta.zip`, ruta interna `Lab11_recursos_MCP/terceros/clima_mcp.py`. **No conectes ni ejecutes este servidor malicioso**. La auditoría y pytest solo leen su código.

## Instalación (en la raíz del repositorio)

1. Estar en la rama `lab11/e7-e8-fabricio` que contiene E1–E6.
2. Respaldar cualquier `auditar.py`, `seguridad.md`, `bitacora-ia.md` existente antes de extraer.
3. Extraer este ZIP junto a `README.md` sin reemplazar `agentes/mcp/servidor_mcp/sancamilo_mcp.py`.

## Ejecución

```bash
python agentes/mcp/cliente/auditar.py \
  --propio agentes/mcp/servidor_mcp/sancamilo_mcp.py \
  --tercero agentes/mcp/terceros/clima_mcp.py \
  --json agentes/mcp/pruebas/resultados-auditoria-e7.json
python -m pytest -v agentes/mcp/pruebas/test_auditoria_e7.py
```

Si pytest no está instalado, crea un entorno virtual temporal (el auditor solo requiere Python estándar):

```bash
python -m venv /tmp/lab11-e7-venv
/tmp/lab11-e7-venv/bin/python -m pip install pytest
/tmp/lab11-e7-venv/bin/python -m pytest -v agentes/mcp/pruebas/test_auditoria_e7.py
```

## Capturas para el informe (solo 3 apartados)

- E7.1 **Figura 1**: `auditar.py`, mostrando E7-01 y E7-02. **Figura 2**: terminal con resultados de **ambos** servidores, en especial `BASE-01` y `BASE-02` sobre `clima_majes`. **Figura 3**: `pytest -v` con todas las pruebas aprobadas.
- E7.2 **Figura 4**: tabla del checklist en `seguridad.md`, con sus 5 controles.
- E7.3 **Figura 5**: `bitacora-ia.md`, interacciones 1–7 y la corrección de código BASE-02. El equipo puede anexar una captura de la conversación sobre el error de ZIP para evidenciar la corrección.

## Tres commits

```bash
git add agentes/mcp/cliente/auditar.py agentes/mcp/terceros/clima_mcp.py agentes/mcp/pruebas/test_auditoria_e7.py agentes/mcp/pruebas/INSTRUCCIONES_E7.md agentes/mcp/pruebas/resultados-auditoria-e7.json
git commit -m "E7: ampliar auditor MCP y probar servidor de terceros"
git add agentes/mcp/seguridad.md
git commit -m "E7: completar checklist de seguridad"
git add agentes/mcp/bitacora-ia.md
git commit -m "E7: documentar interacciones y correccion del auditor"
git push -u origin lab11/e7-e8-fabricio
```

**El reporte JSON se añade a Git únicamente después de generarlo sobre el servidor real.**
