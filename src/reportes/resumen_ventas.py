"""HU-12: exportación CSV de ventas pagadas por puesto (solo lectura)."""

from __future__ import annotations

import csv
import io
from decimal import Decimal
from typing import Iterable
from uuid import UUID

from src.pedidos.dominio import EstadoPedido, EstadoPedidoPuesto, Pedido


CABECERA = ("producto_id", "producto", "cantidad", "total_soles")
PREFIJOS_FORMULA = ("=", "+", "-", "@")
CONTROL_INICIAL = ("\t", "\n")


def _nombre_seguro(nombre: str) -> str:
    """Evita que Excel interprete nombres potencialmente maliciosos como fórmulas.

    CR se normaliza a LF porque csv.writer con lineterminator "\\n" no cita CR en
    Python 3.10; LF siempre se cita. Tabulación o salto inicial también reciben
    apóstrofo (OWASP, CSV Injection).
    """
    nombre = nombre.replace("\r\n", "\n").replace("\r", "\n")
    if nombre.startswith(CONTROL_INICIAL) or nombre.lstrip(" \t\n").startswith(PREFIJOS_FORMULA):
        return "'" + nombre
    return nombre


def _agrupar_ventas(pedidos: Iterable[Pedido], puesto_id: UUID) -> dict[UUID, tuple[str, int, Decimal]]:
    """Reúne líneas del puesto sin duplicar reglas de subtotal del dominio."""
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
    """Devuelve CSV UTF-8 con BOM; quien lo invoca decide si lo guarda."""
    acumulados = _agrupar_ventas(pedidos, puesto_id)
    ordenados = sorted(
        acumulados.items(),
        key=lambda fila: (-fila[1][2], fila[1][0].casefold(), str(fila[0])),
    )
    salida = io.StringIO()
    escritor = csv.writer(salida, delimiter=";", lineterminator="\n")
    escritor.writerow(CABECERA)
    for producto_id, (nombre, cantidad, total) in ordenados:
        escritor.writerow([str(producto_id), _nombre_seguro(nombre), cantidad, f"{total:.2f}"])
    cantidad_total = sum(cantidad for _nombre, cantidad, _total in acumulados.values())
    importe_total = sum((total for _nombre, _cantidad, total in acumulados.values()), Decimal("0"))
    escritor.writerow(["TOTAL", "", cantidad_total, f"{importe_total:.2f}"])
    return "\ufeff" + salida.getvalue()
