"""Figura de E5 (Lab 12): compuertas del borrador vago (v0, v1) frente a la versión final.

Uso: python calidad/figura_compuertas.py  (lee calidad/resultados-e5-*.json)
"""

from __future__ import annotations

import json
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parents[1]
VERSIONES = [("v0", "Borrador v0\n(prompt vago)"), ("v1", "Borrador v1\n(+ adaptador)"),
             ("final", "Versión final\n(spec + TDD + E4)")]
DESTINO = RAIZ / "docs" / "lab12" / "img" / "compuertas-e5.png"


def main() -> None:
    datos = {v: json.loads((RAIZ / "calidad" / f"resultados-e5-{v}.json").read_text(encoding="utf-8"))
             for v, _ in VERSIONES}
    compuertas = list(datos["final"]["compuertas"])
    fig, ax = plt.subplots(figsize=(10, 5.2))
    for col, (version, _) in enumerate(VERSIONES):
        for fila, nombre in enumerate(compuertas):
            estado = datos[version]["compuertas"][nombre]
            color = "#2e7d32" if estado["ok"] else "#c62828"
            ax.add_patch(Rectangle((col, fila), 0.96, 0.92, color=color, alpha=0.85))
            texto = estado["detalle"]
            texto = texto if len(texto) <= 44 else texto[:43] + "..."
            ax.text(col + 0.48, fila + 0.46, texto, ha="center", va="center", color="white", fontsize=8)
    ax.set_xlim(0, len(VERSIONES))
    ax.set_ylim(len(compuertas), 0)
    ax.set_xticks([i + 0.48 for i in range(len(VERSIONES))])
    etiquetas = [f"{et}\n{datos[v]['aprobadas']}/{datos[v]['total']} aprobadas" for v, et in VERSIONES]
    ax.set_xticklabels(etiquetas)
    ax.xaxis.tick_top()
    ax.set_yticks([i + 0.46 for i in range(len(compuertas))])
    ax.set_yticklabels(compuertas)
    ax.tick_params(length=0)
    for borde in ax.spines.values():
        borde.set_visible(False)
    ax.set_title("HU-12 San Camilo en Línea: compuertas de calidad por versión", pad=48)
    fig.tight_layout()
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(DESTINO, dpi=150)
    print(f"Figura guardada en {DESTINO.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
