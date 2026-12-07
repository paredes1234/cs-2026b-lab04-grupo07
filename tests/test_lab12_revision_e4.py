"""E4 (Lab 12): casos que salieron en la revision del PR de la HU-12.

OWASP (CSV Injection) pide anteponer apostrofo tambien a las celdas que empiezan con
tabulacion o retorno de carro. La version revisada solo quitaba espacios y tabulaciones
antes de buscar = + - @, por eso un nombre con CR o LF inicial pasaba sin sanear.
Ademas, con lineterminator="\\n" Python 3.10 escribe un CR del nombre sin comillas y la
fila se parte al abrirla (3.13 si lo cita). Se normaliza CR a LF, que siempre se cita.
"""

import csv
import io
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
from src.reportes.resumen_ventas import exportar_resumen_ventas_puesto

PUESTO = Puesto(id=UUID(int=10), nombre="Puesto 10")


def _exportar_un_producto(nombre: str) -> list[list[str]]:
    producto = Producto(id=UUID(int=101), nombre=nombre, precio=Decimal("0"), stock=10)
    linea = LineaPedido(producto=producto, cantidad=1, precio_unitario=Decimal("2.50"))
    pedido = Pedido(estado=EstadoPedido.PAGADO, pedidos_puesto=[PedidoPuesto(puesto=PUESTO, lineas=[linea])])
    texto = exportar_resumen_ventas_puesto([pedido], PUESTO.id)
    return list(csv.reader(io.StringIO(texto.removeprefix("﻿"), newline=""), delimiter=";"))


@pytest.mark.parametrize("nombre, esperado", [
    ("\r=1+1", "'\n=1+1"),
    ("\n=1+1", "'\n=1+1"),
    ("\r\n@SUM(A1)", "'\n@SUM(A1)"),
    (" \r+51 999", "' \n+51 999"),
])
def test_formula_tras_salto_de_linea_inicial_se_sanea(nombre, esperado):
    assert _exportar_un_producto(nombre)[1][1] == esperado


@pytest.mark.parametrize("nombre, esperado", [("\tTomate", "'\tTomate"), ("\rPapa", "'\nPapa")])
def test_tabulacion_o_salto_inicial_se_sanea(nombre, esperado):
    assert _exportar_un_producto(nombre)[1][1] == esperado


def test_retorno_de_carro_en_medio_no_parte_la_fila():
    tabla = _exportar_un_producto("Queso\rfresco")
    assert tabla[1] == [str(UUID(int=101)), "Queso\nfresco", "1", "2.50"]
    assert tabla[-1] == ["TOTAL", "", "1", "2.50"]


@pytest.mark.parametrize("nombre", ["Tomate - criollo", "Papa @ granel", "Queso 1+1"])
def test_simbolos_en_medio_del_nombre_no_se_modifican(nombre):
    assert _exportar_un_producto(nombre)[1][1] == nombre


@pytest.mark.parametrize("estado", [
    EstadoPedidoPuesto.RECIBIDO,
    EstadoPedidoPuesto.LISTO,
    EstadoPedidoPuesto.RECOGIDO,
    EstadoPedidoPuesto.ENTREGADO,
])
def test_subpedido_no_rechazado_cuenta_como_venta(estado):
    # IA-7: las pruebas de T1 solo usaban RECIBIDO, un filtro "solo RECIBIDO" pasaba igual
    producto = Producto(id=UUID(int=102), nombre="Papa", precio=Decimal("0"), stock=10)
    linea = LineaPedido(producto=producto, cantidad=3, precio_unitario=Decimal("2.00"))
    subpedido = PedidoPuesto(puesto=PUESTO, lineas=[linea], estado=estado)
    pedido = Pedido(estado=EstadoPedido.PAGADO, pedidos_puesto=[subpedido])
    texto = exportar_resumen_ventas_puesto([pedido], PUESTO.id)
    assert texto.endswith("TOTAL;;3;6.00\n")
