"""Borrador v1 (E5, Lab 12): v0 mas un adaptador con el nombre y la firma de la spec.

El equipo solo agrego exportar_resumen_ventas_puesto; el resto del borrador queda igual.
"""
from __future__ import annotations

import csv
import io
from decimal import Decimal
from pathlib import Path
from typing import IO, Iterable, Union
from uuid import UUID

from src.pedidos.dominio import EstadoPedido, EstadoPedidoPuesto, Pedido

COLUMNAS_VENTAS = [
    "pedido_id",
    "pedido_puesto_id",
    "cliente",
    "modalidad",
    "estado_puesto",
    "producto",
    "cantidad",
    "precio_unitario",
    "subtotal",
]


def exportar_ventas_puesto_csv(
    pedidos: Iterable[Pedido],
    puesto_id: UUID,
    destino: Union[str, Path, IO[str]],
) -> Decimal:
    """Exporta a CSV las ventas de un puesto, una fila por línea vendida.

    Cuenta como venta cada PedidoPuesto del puesto indicado cuyo Pedido está
    PAGADO y que no fue RECHAZADO por el puesto.

    `destino` puede ser una ruta (se escribe en UTF-8 con BOM para que Excel
    muestre bien las tildes) o un archivo de texto ya abierto.
    Devuelve el total vendido.
    """
    if isinstance(destino, (str, Path)):
        with open(destino, "w", newline="", encoding="utf-8-sig") as archivo:
            return _escribir_ventas(pedidos, puesto_id, archivo)
    return _escribir_ventas(pedidos, puesto_id, destino)


def _escribir_ventas(
    pedidos: Iterable[Pedido], puesto_id: UUID, archivo: IO[str]
) -> Decimal:
    escritor = csv.writer(archivo)
    escritor.writerow(COLUMNAS_VENTAS)
    total = Decimal("0")

    for pedido in pedidos:
        if pedido.estado != EstadoPedido.PAGADO:
            continue
        for pedido_puesto in pedido.pedidos_puesto:
            if pedido_puesto.puesto.id != puesto_id:
                continue
            if pedido_puesto.estado == EstadoPedidoPuesto.RECHAZADO:
                continue
            for linea in pedido_puesto.lineas:
                subtotal = linea.calcular_subtotal()
                total += subtotal
                escritor.writerow([
                    pedido.id,
                    pedido_puesto.id,
                    pedido.cliente.nombre,
                    pedido.modalidad.value,
                    pedido_puesto.estado.value,
                    linea.producto.nombre,
                    linea.cantidad,
                    linea.precio_unitario,
                    subtotal,
                ])

    return total


def exportar_resumen_ventas_puesto(pedidos, puesto_id):
    """Adaptador al contrato de la spec: devuelve el CSV como texto."""
    salida = io.StringIO()
    exportar_ventas_puesto_csv(pedidos, puesto_id, salida)
    return salida.getvalue()
