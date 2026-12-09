"""E7: ¿podemos confiar en el modelo juez? Se compara con dos integrantes antes de usarlo.

Métricas: acuerdo exacto, acuerdo +-1 y kappa de Cohen con ponderación cuadrática (escala 1-5).
Uso: python evaluacion/evals/juez/concordancia.py [--archivo calificaciones.json]
"""

import argparse
import json
import sys
from pathlib import Path

PERSONAS = ["integrante_a", "integrante_b"]


def kappa_cuadratica(a: list[int], b: list[int], k: int = 5) -> float:
    n = len(a)
    obs = [[0] * k for _ in range(k)]
    for x, y in zip(a, b, strict=True):
        obs[x - 1][y - 1] += 1
    pa = [sum(obs[i]) / n for i in range(k)]
    pb = [sum(obs[i][j] for i in range(k)) / n for j in range(k)]

    def peso(i: int, j: int) -> float:
        return (i - j) ** 2 / (k - 1) ** 2

    d_obs = sum(peso(i, j) * obs[i][j] / n for i in range(k) for j in range(k))
    d_esp = sum(peso(i, j) * pa[i] * pb[j] for i in range(k) for j in range(k))
    return 1 - d_obs / d_esp if d_esp else 1.0


def comparar(items: list[dict], x: str, y: str) -> tuple[float, float, float]:
    a, b = [d[x] for d in items], [d[y] for d in items]
    exacto = sum(i == j for i, j in zip(a, b, strict=True)) / len(a)
    uno = sum(abs(i - j) <= 1 for i, j in zip(a, b, strict=True)) / len(a)
    return exacto, uno, kappa_cuadratica(a, b)


def desacuerdos(items: list[dict], juez: str, personas: list[str]) -> list[str]:
    """Casos donde el juez se aleja 2 o más puntos de alguna persona."""
    return [d["id"] for d in items if any(abs(d[juez] - d[p]) >= 2 for p in personas)]


def faltantes(items: list[dict], personas: list[str]) -> list[str]:
    return [f"{d['id']}:{p}" for d in items for p in personas if d.get(p) is None]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archivo", default=str(Path(__file__).with_name("calificaciones.json")))
    args = parser.parse_args()
    items = json.loads(Path(args.archivo).read_text(encoding="utf-8"))["items"]

    pendientes = faltantes(items, PERSONAS)
    if pendientes:
        print(f"Faltan {len(pendientes)} calificaciones humanas, por ejemplo {pendientes[:3]}")
        return 1

    print(f"{'Par comparado':<30}{'Exacto':>8}{'+-1':>8}{'Kappa ponderada':>17}")
    for x, y in [tuple(PERSONAS)] + [("juez", p) for p in PERSONAS]:
        e, u, k = comparar(items, x, y)
        print(f"{x + ' vs ' + y:<30}{e:>8.0%}{u:>8.0%}{k:>17.2f}")

    lista = desacuerdos(items, "juez", PERSONAS)
    print(f"\nDesacuerdos de 2 o más puntos a revisar: {', '.join(lista) or 'ninguno'}")
    if lista:
        resto = [d for d in items if d["id"] not in lista]
        if len(resto) > 1:
            for p in PERSONAS:
                _, _, k = comparar(resto, "juez", p)
                print(f"Sin esos casos: juez vs {p} -> kappa {k:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
