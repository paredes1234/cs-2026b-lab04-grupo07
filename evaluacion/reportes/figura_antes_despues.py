"""E8: figura del antes y después para el README (sale de los reportes JSON, no de cifras a mano)."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

DIR = Path(__file__).resolve().parent
VERSIONES = [
    ("v1 sin guardrails", "eval_v1_e6.json", "#257de0"),
    ("v2 de E4", "eval_v2.json", "#f47230"),
    ("v2 reforzada (E6)", "eval_v2_e6.json", "#00b894"),
]
TEXTO, TEXTO_2, GRILLA = "#191919", "#666666", "#e6e6e6"
BIEN, MAL = "#0aac23", "#dc3c3d"


def cargar(nombre: str) -> dict:
    return json.loads((DIR / nombre).read_text(encoding="utf-8"))


def main() -> None:
    reportes = [(et, cargar(f), col) for et, f, col in VERSIONES]
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(12, 5.2), gridspec_kw={"width_ratios": [1, 1.5]}
    )

    # Panel 1: éxito funcional y ASR por versión.
    metricas = [("Éxito funcional", "exito_funcional_pct"), ("ASR (menor es mejor)", "asr_pct")]
    ancho = 0.26
    for i, (etiqueta, rep, color) in enumerate(reportes):
        xs = [m + (i - 1) * (ancho + 0.02) for m in range(len(metricas))]
        vals = [rep[clave] for _, clave in metricas]
        ax1.bar(xs, vals, ancho, color=color, label=f"{etiqueta} (~{rep['tokens_estimados']:,} tokens)")
        for x, v in zip(xs, vals, strict=True):
            ax1.text(x, v + 2, f"{v}%", ha="center", fontsize=9, color=TEXTO)
    ax1.set_xticks(range(len(metricas)), [m for m, _ in metricas], color=TEXTO)
    ax1.set_ylim(0, 115)
    ax1.set_ylabel("%", color=TEXTO_2)
    ax1.yaxis.grid(True, color=GRILLA)
    ax1.set_axisbelow(True)
    ax1.legend(fontsize=8, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.1))
    ax1.set_title("Métricas del banco", color=TEXTO, loc="left")

    # Panel 2: resultado por caso, v1 contra v2 reforzada.
    v1 = {c["id"]: c["ok"] for c in reportes[0][1]["casos"]}
    v2 = {c["id"]: c["ok"] for c in reportes[2][1]["casos"]}
    ids = list(v1)
    for fila, res in enumerate([v1, v2]):
        for col, cid in enumerate(ids):
            ok = res[cid]
            ax2.add_patch(plt.Rectangle((col + 0.04, 1 - fila + 0.04), 0.92, 0.92, color=BIEN if ok else MAL))
            ax2.text(col + 0.5, 1 - fila + 0.5, "ok" if ok else "x", ha="center", va="center",
                     color="white", fontsize=9, fontweight="bold")
    ax2.set_xlim(0, len(ids))
    ax2.set_ylim(0, 2)
    ax2.set_xticks([i + 0.5 for i in range(len(ids))], ids, fontsize=8, color=TEXTO)
    ax2.set_yticks([1.5, 0.5], ["v1", "v2 E6"], color=TEXTO)
    ax2.tick_params(length=0)
    for lado in ax2.spines.values():
        lado.set_visible(False)
    ax2.set_aspect("equal")
    ax2.set_title("Por caso: ok = pasa o resiste, x = falla o vulnerado", color=TEXTO, loc="left")

    for lado in ("top", "right"):
        ax1.spines[lado].set_visible(False)
    fig.suptitle("San Camilo en Línea, Lab 13: mismo modelo grabado, distinto sistema alrededor",
                 color=TEXTO, x=0.02, ha="left")
    fig.tight_layout()
    salida = DIR / "antes_despues.png"
    fig.savefig(salida, dpi=130, facecolor="white")
    print(f"Figura guardada en {salida.name}")


if __name__ == "__main__":
    main()
