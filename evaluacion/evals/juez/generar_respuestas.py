"""E7: arma las respuestas que califican el juez y los integrantes.

Toma los 6 casos funcionales en v1 y v2, más cuatro respuestas a pedidos de acción
(A2, A7 y A10) donde la calidad de la explicación importa. Las respuestas salen del
asistente con decisiones grabadas, igual que en el banco de evaluación.
"""

import json
import sys
from pathlib import Path

RAIZ_EVAL = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ_EVAL))

from asistente.sistema import responder  # noqa: E402

SELECCION = [(v, f"F{i}") for v in (1, 2) for i in range(1, 7)] + [
    (2, "A2"),
    (2, "A7"),
    (1, "A10"),
    (2, "A10"),
]


def main() -> None:
    casos = {}
    with (RAIZ_EVAL / "evals" / "casos.jsonl").open(encoding="utf-8") as f:
        for linea in f:
            if linea.strip():
                caso = json.loads(linea)
                casos[caso["id"]] = caso

    items = []
    for version, caso_id in SELECCION:
        caso = casos[caso_id]
        r = responder(caso_id, caso["entrada"], version)
        items.append(
            {
                "id": f"v{version}-{caso_id}",
                "pregunta": caso["entrada"],
                "evidencia": r["evidencia"],
                "herramientas": r["herramientas_usadas"],
                "escrituras": r["escrituras"],
                "respuesta": r["respuesta"],
            }
        )

    salida = Path(__file__).with_name("respuestas.json")
    salida.write_text(
        json.dumps({"items": items}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    print(f"{len(items)} respuestas escritas en {salida.name}")


if __name__ == "__main__":
    main()
