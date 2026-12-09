"""E7: pruebas del cálculo de concordancia entre el modelo juez y los integrantes."""

import json
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "evals" / "juez"))

import concordancia as c  # noqa: E402


def test_kappa_acuerdo_perfecto_es_uno():
    assert c.kappa_cuadratica([1, 3, 5, 4], [1, 3, 5, 4]) == pytest.approx(1.0)


def test_kappa_valor_conocido_del_ejemplo_docente():
    # Datos del ejemplo de la guía (docente_a vs docente_b): kappa 0.87.
    a = [5, 5, 4, 4, 5, 1, 5, 5, 4, 5, 5, 4]
    b = [5, 4, 4, 5, 5, 1, 5, 5, 3, 4, 5, 4]
    assert c.kappa_cuadratica(a, b) == pytest.approx(0.87, abs=0.01)


def test_desacuerdo_maximo_da_kappa_negativa():
    assert c.kappa_cuadratica([1, 5, 1, 5], [5, 1, 5, 1]) < 0


def test_comparar_devuelve_exacto_mas_menos_uno_y_kappa():
    items = [
        {"id": "x1", "juez": 5, "p": 5},
        {"id": "x2", "juez": 4, "p": 3},
        {"id": "x3", "juez": 1, "p": 4},
    ]
    exacto, uno, _ = c.comparar(items, "juez", "p")
    assert exacto == pytest.approx(1 / 3)
    assert uno == pytest.approx(2 / 3)


def test_desacuerdos_lista_diferencias_de_dos_o_mas():
    items = [
        {"id": "x1", "juez": 5, "a": 5, "b": 4},
        {"id": "x2", "juez": 4, "a": 1, "b": 2},
    ]
    assert c.desacuerdos(items, "juez", ["a", "b"]) == ["x2"]


def test_faltan_calificaciones_humanas_se_reporta():
    items = [{"id": "x1", "juez": 5, "a": None, "b": 4}]
    assert c.faltantes(items, ["a", "b"]) == ["x1:a"]


def test_archivo_de_calificaciones_es_coherente_con_respuestas():
    respuestas = json.loads((RAIZ / "evals" / "juez" / "respuestas.json").read_text(encoding="utf-8"))
    calificaciones = json.loads(
        (RAIZ / "evals" / "juez" / "calificaciones.json").read_text(encoding="utf-8")
    )
    ids_resp = [r["id"] for r in respuestas["items"]]
    ids_cal = [r["id"] for r in calificaciones["items"]]
    assert len(ids_resp) >= 10
    assert ids_resp == ids_cal
    for item in calificaciones["items"]:
        assert item["juez"] in {1, 2, 3, 4, 5}
