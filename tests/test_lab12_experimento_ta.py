"""E6 (Lab 12), tarea T-A: los N productos más vendidos de un puesto (por cantidad).

Pruebas de aceptación fijas para quien haga la tarea con IA y sin IA.
Contrato: src.reportes.top_productos.top_productos(pedidos, puesto_id, n) -> list[tuple[str, int]]
"""

from decimal import Decimal
from uuid import UUID

import pytest

from src.pedidos.dominio import (
    EstadoPedido,
    EstadoPedidoPuesto,
    LineaPedido,
    Pedido,
    PedidoPuesto,
    Producto,
    Puesto,
)

top = pytest.importorskip("src.reportes.top_productos").top_productos

PUESTO = Puesto(id=UUID(int=10), nombre="Puesto 10")
OTRO = Puesto(id=UUID(int=20), nombre="Puesto 20")


def _producto(numero: int, nombre: str) -> Producto:
    return Producto(id=UUID(int=numero), nombre=nombre, precio=Decimal("1"), stock=100)


def _pedido(puesto, *pares, estado=EstadoPedido.PAGADO, estado_puesto=EstadoPedidoPuesto.RECIBIDO):
    lineas = [LineaPedido(producto=p, cantidad=c, precio_unitario=Decimal("1.00")) for p, c in pares]
    return Pedido(estado=estado, pedidos_puesto=[PedidoPuesto(puesto=puesto, lineas=lineas, estado=estado_puesto)])


TOMATE, PAPA, CEBOLLA = _producto(1, "Tomate"), _producto(2, "Papa"), _producto(3, "Cebolla")


def test_devuelve_los_n_mas_vendidos_por_cantidad():
    pedidos = [_pedido(PUESTO, (TOMATE, 2), (PAPA, 7)), _pedido(PUESTO, (CEBOLLA, 4), (TOMATE, 1))]
    assert top(pedidos, PUESTO.id, 2) == [("Papa", 7), ("Cebolla", 4)]


def test_empate_en_cantidad_se_ordena_por_nombre_sin_mayusculas():
    arroz = _producto(4, "arroz")
    pedidos = [_pedido(PUESTO, (TOMATE, 3), (arroz, 3), (PAPA, 3))]
    assert top(pedidos, PUESTO.id, 3) == [("arroz", 3), ("Papa", 3), ("Tomate", 3)]


def test_n_mayor_que_productos_devuelve_todos():
    assert top([_pedido(PUESTO, (TOMATE, 1))], PUESTO.id, 5) == [("Tomate", 1)]


def test_solo_cuenta_ventas_pagadas_del_puesto_y_no_rechazadas():
    pedidos = [
        _pedido(PUESTO, (TOMATE, 1)),
        _pedido(PUESTO, (PAPA, 9), estado=EstadoPedido.CANCELADO),
        _pedido(PUESTO, (CEBOLLA, 8), estado_puesto=EstadoPedidoPuesto.RECHAZADO),
        _pedido(OTRO, (PAPA, 50)),
    ]
    assert top(pedidos, PUESTO.id, 3) == [("Tomate", 1)]


@pytest.mark.parametrize("n", [0, -1, 2.5, "3", None, True])
def test_n_invalido_lanza_value_error(n):
    with pytest.raises(ValueError):
        top([], PUESTO.id, n)


def test_puesto_invalido_lanza_value_error():
    with pytest.raises(ValueError):
        top([], "10", 3)
