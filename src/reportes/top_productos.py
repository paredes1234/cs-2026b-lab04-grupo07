"""E6 (Lab 12), tarea T-A: los N productos más vendidos de un puesto, por cantidad."""

from __future__ import annotations

from typing import Iterable
from uuid import UUID

from src.pedidos.dominio import Pedido
from src.reportes.resumen_ventas import _agrupar_ventas


def top_productos(pedidos: Iterable[Pedido], puesto_id: UUID, n: int) -> list[tuple[str, int]]:
    """Devuelve (nombre, cantidad) de mayor a menor cantidad; empates por nombre sin mayúsculas.

    Reutiliza la regla de venta de la HU-12 (PAGADO, puesto pedido, no RECHAZADO).
    """
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError("n debe ser un entero mayor o igual a 1")
    acumulados = _agrupar_ventas(pedidos, puesto_id)
    filas = [(nombre, cantidad) for nombre, cantidad, _total in acumulados.values()]
    filas.sort(key=lambda fila: (-fila[1], fila[0].casefold()))
    return filas[:n]
