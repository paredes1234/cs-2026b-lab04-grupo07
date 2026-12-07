"""E6 (Lab 12), tarea T-B: importe vendido por un puesto según la modalidad de entrega.

Pruebas de aceptación fijas para quien haga la tarea con IA y sin IA.
Contrato: src.reportes.ventas_modalidad.ventas_por_modalidad(pedidos, puesto_id) -> dict[str, Decimal]
"""

from decimal import Decimal
from uuid import UUID

import pytest

from src.pedidos.dominio import (
    EstadoPedido,
    EstadoPedidoPuesto,
    LineaPedido,
    ModalidadEntrega,
    Pedido,
    PedidoPuesto,
    Producto,
    Puesto,
)

ventas = pytest.importorskip("src.reportes.ventas_modalidad").ventas_por_modalidad

PUESTO = Puesto(id=UUID(int=10), nombre="Puesto 10")
OTRO = Puesto(id=UUID(int=20), nombre="Puesto 20")
TOMATE = Producto(id=UUID(int=1), nombre="Tomate", precio=Decimal("1"), stock=100)


def _pedido(puesto, cantidad, precio, modalidad, estado=EstadoPedido.PAGADO,
            estado_puesto=EstadoPedidoPuesto.RECIBIDO):
    linea = LineaPedido(producto=TOMATE, cantidad=cantidad, precio_unitario=Decimal(precio))
    return Pedido(estado=estado, modalidad=modalidad,
                  pedidos_puesto=[PedidoPuesto(puesto=puesto, lineas=[linea], estado=estado_puesto)])


def test_suma_importe_por_modalidad():
    pedidos = [
        _pedido(PUESTO, 2, "3.50", ModalidadEntrega.RECOJO),
        _pedido(PUESTO, 1, "4.00", ModalidadEntrega.DELIVERY),
        _pedido(PUESTO, 1, "0.10", ModalidadEntrega.DELIVERY),
    ]
    assert ventas(pedidos, PUESTO.id) == {"RECOJO": Decimal("7.00"), "DELIVERY": Decimal("4.10")}


def test_sin_ventas_devuelve_ambas_modalidades_en_cero():
    assert ventas([], PUESTO.id) == {"RECOJO": Decimal("0"), "DELIVERY": Decimal("0")}


def test_solo_cuenta_ventas_pagadas_del_puesto_y_no_rechazadas():
    pedidos = [
        _pedido(PUESTO, 1, "5.00", ModalidadEntrega.RECOJO),
        _pedido(PUESTO, 9, "5.00", ModalidadEntrega.RECOJO, estado=EstadoPedido.PAGO_PENDIENTE),
        _pedido(PUESTO, 8, "5.00", ModalidadEntrega.DELIVERY, estado_puesto=EstadoPedidoPuesto.RECHAZADO),
        _pedido(OTRO, 50, "5.00", ModalidadEntrega.DELIVERY),
    ]
    assert ventas(pedidos, PUESTO.id) == {"RECOJO": Decimal("5.00"), "DELIVERY": Decimal("0")}


def test_importes_son_decimal():
    resultado = ventas([_pedido(PUESTO, 3, "0.10", ModalidadEntrega.RECOJO)], PUESTO.id)
    assert all(isinstance(v, Decimal) for v in resultado.values())
    assert resultado["RECOJO"] == Decimal("0.30")


@pytest.mark.parametrize("identificador", ["10", 10, None])
def test_puesto_invalido_lanza_value_error(identificador):
    with pytest.raises(ValueError):
        ventas([], identificador)
