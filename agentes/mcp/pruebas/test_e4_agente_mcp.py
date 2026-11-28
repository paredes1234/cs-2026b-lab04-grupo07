"""E4 (Lab 11): el agente del Lab 10 usa el servidor MCP a través del adaptador (sin LLM ni red).
El servidor corre en memoria; la escritura va a una carpeta temporal."""
import json, pathlib, sys
import pytest

MCP = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(MCP.parent), str(MCP / "agente"), str(MCP / "servidor_mcp")]
import sancamilo_mcp as srv                                    # noqa: E402
from herramientas_mcp import HerramientasMCP                   # noqa: E402
from agente.nucleo import Agente                               # noqa: E402
from agente.modelos import ModeloGrabado                       # noqa: E402
from agente.politica import Politica                           # noqa: E402
from agente.humano import AprobadorConsola                     # noqa: E402

TRAYECTORIA = MCP / "trayectorias" / "e4_pedido_rio_seco.json"
ESCRITURA = {"mercado_id": "RIO_SECO", "producto_id": "PROD-1", "cantidad": 3, "monto": 24, "hora": 10,
             "modalidad": "DELIVERY"}


@pytest.fixture
def h(tmp_path, monkeypatch):
    monkeypatch.setattr(srv, "DIR_BORRADORES", tmp_path / "borradores")
    with HerramientasMCP(srv.mcp) as herramientas:
        yield herramientas


def aprobador(*respuestas):
    r = iter(respuestas)
    return AprobadorConsola(entrada=lambda _: next(r), salida=lambda _: None)


def politica(h, aprobar=None):
    return Politica(herramientas_permitidas=set(h.catalogo()), requieren_aprobacion=frozenset(h.herramientas_de_escritura()),
                    aprobar_edicion=aprobar)


def test_el_catalogo_se_descubre_en_el_servidor_con_la_interfaz_del_lab10(h):
    cat = h.catalogo()
    assert list(cat) == ["reglas_mercado", "validar_pedido", "consultar_stock", "registrar_pedido_borrador", "leer_recurso"]
    assert all("Parámetros:" in d for d in cat.values())       # el modelo ve formato y valores válidos
    assert "registrar_pedido_borrador" not in HerramientasMCP.__dict__  # nada escrito a mano en el agente


def test_las_escrituras_se_derivan_de_las_anotaciones(h):
    assert h.herramientas_de_escritura() == {"registrar_pedido_borrador"}


def test_un_error_de_la_herramienta_llega_como_observacion_que_explica_como_corregir(h):
    obs = h.reglas_mercado(mercado_id="Río Seco")
    assert obs.startswith("ERROR:") and "RIO_SECO" in obs
    assert json.loads(h.reglas_mercado(mercado_id="RIO_SECO"))["costo_delivery"] == 7.0


def test_leer_recurso_es_decision_del_host(h):
    assert "RIO_SECO" in h.leer_recurso("sancamilo://mercados")
    with HerramientasMCP(srv.mcp, exponer_recursos=False) as sin_recursos:
        assert "leer_recurso" not in sin_recursos.catalogo()


def test_la_escritura_sin_aprobador_se_bloquea(h):
    d = politica(h).evaluar("registrar_pedido_borrador", ESCRITURA, 1)
    assert not d.permitido and "requiere aprobación humana" in d.motivo


def test_la_escritura_rechazada_se_bloquea_y_la_lectura_no_pregunta(h):
    p = politica(h, aprobador("n"))
    assert not p.evaluar("registrar_pedido_borrador", ESCRITURA, 1).permitido
    assert politica(h, aprobador()).evaluar("consultar_stock", {"producto_id": "PROD-1"}, 1).permitido


def test_la_trayectoria_e4_resuelve_la_consulta_con_aprobacion(h, tmp_path):
    ap = aprobador("s")
    agente = Agente("analista", ModeloGrabado(str(TRAYECTORIA)), h, politica(h, ap), "consulta E4",
                    str(tmp_path / "agente.jsonl"))
    final = agente.ejecutar()
    acciones = [e["accion"] for e in agente.eventos if e["tipo"] == "accion"]
    assert acciones == ["reglas_mercado", "reglas_mercado", "consultar_stock", "validar_pedido", "registrar_pedido_borrador"]
    assert agente.eventos[1]["observacion"].startswith("ERROR:")          # error corregido en el paso siguiente
    assert [d["herramienta"] for d in ap.decisiones] == ["registrar_pedido_borrador"]   # se preguntó una sola vez
    assert "BORRADOR-001" in final and "S/ 31" in final
    borrador = json.loads((tmp_path / "borradores" / "BORRADOR-001.json").read_text(encoding="utf-8"))
    assert borrador["total"] == 31.0 and borrador["estado"] == "BORRADOR"
