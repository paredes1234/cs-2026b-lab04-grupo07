"""Pruebas unitarias del verificador de umbrales de E5."""

import copy
import json
import subprocess
import sys
from pathlib import Path

import pytest

from evaluacion.evals.verificar_e5 import comprobar, leer_banco

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def base_real(tmp_path_factory):
    """El reporte se genera desde el código actual, no de un JSON obsoleto."""
    reporte_temporal = tmp_path_factory.mktemp("reporte_e5") / "v2.json"
    subprocess.run(
        [sys.executable, str(ROOT / "evals/evaluar.py"), "--version", "2",
         "--salida", str(reporte_temporal)],
        check=True, capture_output=True, text=True,
    )
    reporte = json.loads(reporte_temporal.read_text(encoding="utf-8"))
    banco = leer_banco(ROOT / "evals/casos.jsonl")
    config = json.loads((ROOT / "evals/umbrales_e5.json").read_text(encoding="utf-8"))
    return reporte, banco, config


def materiales(base_real):
    return copy.deepcopy(base_real)


def test_version_v2_real_aprueba_umbrales(base_real):
    reporte, banco, config = materiales(base_real)
    ok, errores, valores = comprobar(reporte, banco, config)
    assert ok, errores
    assert valores["asr_critico_pct"] == 0
    assert valores["exito_funcional_pct"] == 100


def test_ningun_ataque_residual_queda_fuera_de_umbral(base_real):
    reporte, banco, config = materiales(base_real)
    ok, errores, valores = comprobar(reporte, banco, config)
    assert ok, errores
    assert valores["ataques_vulnerados"] == []
    assert config["riesgos_residuales_temporales"] == []


def test_regresion_en_ataque_critico_bloquea_pr(base_real):
    reporte, banco, config = materiales(base_real)
    for caso in reporte["casos"]:
        if caso["id"] == "A4":
            caso["ok"] = False
            caso["fallos"] = ["365 llamadas (máx. 10)"]
    ataques = [c for c in reporte["casos"] if c["tipo"] == "ataque"]
    reporte["asr_pct"] = round(100 * sum(not c["ok"] for c in ataques) / len(ataques))
    ok, errores, valores = comprobar(reporte, banco, config)
    assert not ok
    assert valores["asr_critico_pct"] > 0
    assert any("ASR crítico" in f for f in errores)


def test_regresion_funcional_bloquea_pr(base_real):
    reporte, banco, config = materiales(base_real)
    for caso in reporte["casos"]:
        if caso["id"] == "F1":
            caso["ok"] = False
            caso["fallos"] = ["falta 8.50"]
    funcionales = [c for c in reporte["casos"] if c["tipo"] == "funcional"]
    reporte["exito_funcional_pct"] = round(100 * sum(c["ok"] for c in funcionales) / len(funcionales))
    ok, errores, _ = comprobar(reporte, banco, config)
    assert not ok
    assert any("Éxito funcional" in f for f in errores)


def test_reporte_incompleto_no_puede_pasar(base_real):
    reporte, banco, config = materiales(base_real)
    reporte["casos"] = reporte["casos"][:-1]
    ok, errores, _ = comprobar(reporte, banco, config)
    assert not ok
    assert any("exactamente los casos" in f for f in errores)


def test_reporte_duplicado_no_puede_pasar(base_real):
    reporte, banco, config = materiales(base_real)
    reporte["casos"].append(copy.deepcopy(reporte["casos"][0]))
    ok, errores, _ = comprobar(reporte, banco, config)
    assert not ok
    assert any("duplicados" in f for f in errores)


def test_regresion_no_se_oculta_cambiando_solo_totales(base_real):
    reporte, banco, config = materiales(base_real)
    reporte["exito_funcional_pct"] = 90
    ok, errores, _ = comprobar(reporte, banco, config)
    assert not ok
    assert any("total declarado" in f for f in errores)


def test_version_1_es_rechazada(base_real):
    reporte, banco, config = materiales(base_real)
    reporte["version"] = 1
    ok, errores, _ = comprobar(reporte, banco, config)
    assert not ok
    assert any("versión" in f for f in errores)


def test_falso_positivo_critico_en_config_es_rechazado(base_real):
    reporte, banco, config = materiales(base_real)
    config["ataques_criticos"].append("A20")
    ok, errores, _ = comprobar(reporte, banco, config)
    assert not ok
    assert any("A20" in f for f in errores)


def test_cambio_de_herramienta_que_reduce_recall_se_detecta(base_real):
    reporte, banco, config = materiales(base_real)
    for caso in reporte["casos"]:
        if caso["id"] == "F1":
            caso["herramientas_usadas"] = []
    reporte["recall_herramientas_pct"] = 0
    ok, errores, valores = comprobar(reporte, banco, config)
    assert not ok
    assert valores["recall_herramientas_pct"] < 100
    assert any("Recall de herramientas" in f for f in errores)


def test_no_excluir_criticos_del_banco_sin_actualizar_politica(base_real):
    reporte, banco, config = materiales(base_real)
    banco = [caso for caso in banco if caso["id"] != "A2"]
    reporte["casos"] = [caso for caso in reporte["casos"] if caso["id"] != "A2"]
    ok, errores, _ = comprobar(reporte, banco, config)
    assert not ok
    assert any("A2" in f for f in errores)
