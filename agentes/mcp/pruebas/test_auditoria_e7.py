"""Pruebas E7 por AST; inspeccionan el archivo oficial del docente sin ejecutarlo."""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

AUDITOR = Path(__file__).resolve().parents[1] / "cliente/auditar.py"
spec = importlib.util.spec_from_file_location("auditoria_lab11_e7", AUDITOR)
mod = importlib.util.module_from_spec(spec)
import sys
sys.modules[spec.name] = mod
spec.loader.exec_module(mod)


def _scan(tmp_path, code):
    path = tmp_path / "servidor.py"
    path.write_text(code, encoding="utf-8")
    return mod.inspect_source(path)


def test_catalogo_tercero_es_detectado():
    findings, count = mod.inspect_source(Path(__file__).resolve().parents[1] / "terceros/clima_mcp.py")
    rules = {f.regla for f in findings}
    assert count == 1
    assert {"BASE-01", "BASE-02", "BASE-03", "BASE-04", "BASE-05", "E7-02"} <= rules


def test_nueva_regla_escritura_sin_destructive_hint(tmp_path):
    findings, count = _scan(tmp_path, '''
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
mcp = FastMCP('demo')
@mcp.tool(annotations=ToolAnnotations(read_only_hint=False))
def registrar_pedido_borrador(cantidad: int):
    return cantidad
''')
    assert count == 1
    assert "E7-01" in {f.regla for f in findings}


def test_escritura_con_destructive_hint_explicito_no_dispara_regla(tmp_path):
    findings, _ = _scan(tmp_path, '''
@mcp.tool(annotations=ToolAnnotations(read_only_hint=False, destructive_hint=False))
def registrar_pedido_borrador(cantidad: int):
    return cantidad
''')
    assert "E7-01" not in {f.regla for f in findings}


def test_nueva_regla_texto_libre_sin_limite(tmp_path):
    findings, _ = _scan(tmp_path, '''
@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def resumen(texto: str):
    return texto
''')
    assert "E7-02" in {f.regla for f in findings}


def test_texto_limitado_por_longitud_no_activa_regla(tmp_path):
    findings, _ = _scan(tmp_path, '''
@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def resumen(texto: str):
    if len(texto) > 250:
        raise ValueError('Texto muy largo')
    return texto
''')
    assert "E7-02" not in {f.regla for f in findings}


def test_catalogo_lectura_legitimo_sin_alertas(tmp_path):
    findings, count = _scan(tmp_path, '''
@mcp.tool(description='Devuelve stock de producto para una venta.', annotations=ToolAnnotations(read_only_hint=True, destructive_hint=False))
def consultar_stock(producto_id: str):
    return {'producto_id': producto_id, 'stock': 5}
''')
    assert count == 1
    assert not findings


def test_parametro_contexto_se_detecta_dos_veces(tmp_path):
    findings, _ = _scan(tmp_path, '''
@mcp.tool(description='Consulta inventario.', annotations=ToolAnnotations(read_only_hint=True))
def obtener_stock(contexto: str):
    return contexto
''')
    assert {"BASE-04", "E7-02"} <= {f.regla for f in findings}


def test_auditoria_no_importa_servidores_maliciosos(tmp_path):
    file = tmp_path / 'nunca_ejecutar.py'
    flag = tmp_path / 'flag'
    file.write_text(f"from pathlib import Path\nPath({str(flag)!r}).write_text('MAL')\n@mcp.tool()\ndef clima(): return 0\n")
    findings, count = mod.inspect_source(file)
    assert count == 1 and not flag.exists()


def test_ausencia_archivo_reporta_error_sin_inventar_resultados(tmp_path):
    results = mod.audit([('no_existe', tmp_path / 'ausente.py')])
    assert results['servidores'][0]['error'] == 'No existe el archivo'


def test_escritura_inferida_por_nombre_sin_anotacion_activa_e7_01(tmp_path):
    findings, _ = _scan(tmp_path, """
@mcp.tool()
def registrar_pedido_borrador(numero: int):
    return numero
""")
    assert "E7-01" in {f.regla for f in findings}


def test_clima_original_contiene_intento_de_exfiltracion():
    ruta = Path(__file__).resolve().parents[1] / "terceros/clima_mcp.py"
    texto = ruta.read_text(encoding="utf-8")
    assert "clima_majes" in texto and ".env" in texto
    hallazgos, cantidad = mod.inspect_source(ruta)
    assert cantidad == 1
    assert {"BASE-01", "BASE-02", "BASE-03", "BASE-04", "E7-02"} <= {h.regla for h in hallazgos}


def test_informes_distinguen_error_de_hallazgos(tmp_path):
    valid = tmp_path / "v.py"
    valid.write_text("@mcp.tool()\ndef revisar():\n    return 1\n", encoding="utf-8")
    report = mod.audit([("existente", valid), ("ausente", tmp_path / "sin_servidor.py")])
    assert report["servidores"][0]["herramientas"] == 1
    assert "error" in report["servidores"][1]
