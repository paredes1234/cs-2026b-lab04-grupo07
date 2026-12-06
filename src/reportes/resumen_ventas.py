"""HU-12: resumen por puesto. Versión intermedia de TDD (T2).

Esta versión permite comprobar selección y agrupación; la ordenación y la
protección de nombres CSV se completan en T3.
"""

from __future__ import annotations

import csv
import io
from decimal import Decimal
from typing import Iterable
from uuid import UUID

from src.pedidos.dominio import EstadoPedido, EstadoPedidoPuesto, Pedido


CABECERA = ("producto_id", "producto", "cantidad", "total_soles")


def _agrupar_ventas(pedidos: Iterable[Pedido], puesto_id: UUID) -> dict[UUID, tuple[str, int, Decimal]]:
    if not isinstance(puesto_id, UUID):
        raise ValueError("Identificador del puesto inválido: se requiere UUID")
    acumulados: dict[UUID, tuple[str, int, Decimal]] = {}
    for pedido in pedidos:
        if pedido.estado != EstadoPedido.PAGADO:
            continue
        for pedido_puesto in pedido.pedidos_puesto:
            if pedido_puesto.puesto.id != puesto_id or pedido_puesto.estado == EstadoPedidoPuesto.RECHAZADO:
                continue
            for linea in pedido_puesto.lineas:
                producto = linea.producto
                nombre, cantidad, total = acumulados.get(producto.id, (producto.nombre, 0, Decimal("0")))
                acumulados[producto.id] = (
                    nombre,
                    cantidad + linea.cantidad,
                    total + linea.calcular_subtotal(),
                )
    return acumulados


def exportar_resumen_ventas_puesto(pedidos: Iterable[Pedido], puesto_id: UUID) -> str:
    """Versión básica: permite verificar negocio antes de ordenar y sanear nombres."""
    acumulados = _agrupar_ventas(pedidos, puesto_id)
    salida = io.StringIO()
    escritor = csv.writer(salida, delimiter=";", lineterminator="\n")
    escritor.writerow(CABECERA)
    for producto_id, (nombre, cantidad, total) in acumulados.items():
        escritor.writerow([str(producto_id), nombre, cantidad, f"{total:.2f}"])
    escritor.writerow([
        "TOTAL", "", sum(fila[1] for fila in acumulados.values()),
        f"{sum((fila[2] for fila in acumulados.values()), Decimal('0')):.2f}",
    ])
    return "\ufeff" + salida.getvalue()
