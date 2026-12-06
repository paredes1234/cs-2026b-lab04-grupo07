"""TDD de HU-12: exportación de ventas pagadas de un puesto (San Camilo en Línea)."""

import csv
import importlib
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


@pytest.fixture
def exportar():
    """Se importa dentro de la prueba para obtener ROJO con pruebas recopiladas en T1."""
    modulo = importlib.import_module("src.reportes.resumen_ventas")
    return modulo.exportar_resumen_ventas_puesto


def crear_puesto(numero: int) -> Puesto:
    return Puesto(id=UUID(int=numero), nombre=f"Puesto {numero}")


def crear_producto(numero: int, nombre: str) -> Producto:
    return Producto(id=UUID(int=numero), nombre=nombre, precio=Decimal("0"), stock=100)


def linea(producto: Producto, cantidad: int, precio: str) -> LineaPedido:
    return LineaPedido(producto=producto, cantidad=cantidad, precio_unitario=Decimal(precio))


def subpedido(puesto: Puesto, *lineas: LineaPedido, estado=EstadoPedidoPuesto.RECIBIDO) -> PedidoPuesto:
    return PedidoPuesto(puesto=puesto, lineas=list(lineas), estado=estado)


def pedido(*subpedidos: PedidoPuesto, estado=EstadoPedido.PAGADO) -> Pedido:
    return Pedido(estado=estado, pedidos_puesto=list(subpedidos))


def filas(csv_texto: str) -> list[list[str]]:
    return list(csv.reader(io.StringIO(csv_texto.removeprefix("\ufeff")), delimiter=";"))


def test_resumen_pagado_agrupa_cantidad_importe_csv_y_bom(exportar):
    puesto = crear_puesto(10)
    tomate = crear_producto(101, "Tomate")
    papa = crear_producto(102, "Papa")
    pedidos = [
        pedido(subpedido(puesto, linea(tomate, 2, "3.50"), linea(papa, 1, "4.00"))),
        pedido(subpedido(puesto, linea(tomate, 1, "3.50"))),
    ]
    texto = exportar(pedidos, puesto.id)
    assert texto.startswith("\ufeff")
    assert filas(texto) == [
        ["producto_id", "producto", "cantidad", "total_soles"],
        [str(tomate.id), "Tomate", "3", "10.50"],
        [str(papa.id), "Papa", "1", "4.00"],
        ["TOTAL", "", "4", "14.50"],
    ]


@pytest.mark.parametrize(
    "estado",
    [EstadoPedido.BORRADOR, EstadoPedido.PAGO_PENDIENTE, EstadoPedido.CANCELADO],
)
def test_excluye_pedidos_no_pagados(exportar, estado):
    puesto = crear_puesto(10)
    producto = crear_producto(101, "Tomate")
    pedidos = [
        pedido(subpedido(puesto, linea(producto, 1, "5.00"))),
        pedido(subpedido(puesto, linea(producto, 8, "5.00")), estado=estado),
    ]
    tabla = filas(exportar(pedidos, puesto.id))
    assert tabla[1] == [str(producto.id), "Tomate", "1", "5.00"]
    assert tabla[-1] == ["TOTAL", "", "1", "5.00"]


def test_excluye_subpedido_rechazado_de_pedido_pagado(exportar):
    puesto = crear_puesto(10)
    tomate = crear_producto(101, "Tomate")
    papa = crear_producto(102, "Papa")
    pedidos = [pedido(
        subpedido(puesto, linea(tomate, 1, "5.00")),
        subpedido(puesto, linea(papa, 10, "8.00"), estado=EstadoPedidoPuesto.RECHAZADO),
    )]
    assert filas(exportar(pedidos, puesto.id)) == [
        ["producto_id", "producto", "cantidad", "total_soles"],
        [str(tomate.id), "Tomate", "1", "5.00"],
        ["TOTAL", "", "1", "5.00"],
    ]


def test_aislamiento_de_puestos_en_un_mismo_pedido(exportar):
    puesto_a = crear_puesto(10)
    puesto_b = crear_puesto(20)
    tomate = crear_producto(101, "Tomate")
    cafe = crear_producto(102, "Café de otro puesto")
    pedidos = [pedido(
        subpedido(puesto_a, linea(tomate, 2, "2.00")),
        subpedido(puesto_b, linea(cafe, 5, "60.00")),
    )]
    resultado = exportar(pedidos, puesto_a.id)
    assert filas(resultado) == [
        ["producto_id", "producto", "cantidad", "total_soles"],
        [str(tomate.id), "Tomate", "2", "4.00"],
        ["TOTAL", "", "2", "4.00"],
    ]
    assert "Café de otro puesto" not in resultado


@pytest.mark.parametrize("nombre", [
    '=HYPERLINK("https://example.invalid")',
    "+SUM(A1:A2)",
    "-2+3",
    "@SUM(A1)",
    "  =1+1",
    "\t@SUM(A1)",
])
def test_nombres_con_formulas_se_anteponen_apostrofe(exportar, nombre):
    puesto = crear_puesto(10)
    producto = crear_producto(101, nombre)
    resultado = filas(exportar([pedido(subpedido(puesto, linea(producto, 1, "2.50")))], puesto.id))
    assert resultado[1] == [str(producto.id), "'" + nombre, "1", "2.50"]


def test_nombre_normal_no_se_modifica(exportar):
    puesto = crear_puesto(10)
    producto = crear_producto(101, "Tomate")
    tabla = filas(exportar([pedido(subpedido(puesto, linea(producto, 1, "2.50")))], puesto.id))
    assert tabla[1][1] == "Tomate"


def test_csv_cita_separadores_comillas_y_saltos_de_linea(exportar):
    puesto = crear_puesto(10)
    nombre = 'Queso; "blanco"\nde campo'
    producto = crear_producto(101, nombre)
    resultado = filas(exportar([pedido(subpedido(puesto, linea(producto, 1, "0.10")))], puesto.id))
    assert resultado[1] == [str(producto.id), nombre, "1", "0.10"]


def test_puesto_sin_ventas_pagadas(exportar):
    puesto = crear_puesto(10)
    producto = crear_producto(101, "Tomate")
    tabla = filas(exportar([pedido(subpedido(puesto, linea(producto, 1, "5.00")),
                                  estado=EstadoPedido.BORRADOR)], puesto.id))
    assert tabla == [
        ["producto_id", "producto", "cantidad", "total_soles"],
        ["TOTAL", "", "0", "0.00"],
    ]


def test_puesto_no_presente_no_recibe_ventas_ajenas(exportar):
    puesto_a = crear_puesto(10)
    puesto_b = crear_puesto(20)
    producto = crear_producto(101, "Tomate")
    tabla = filas(exportar([pedido(subpedido(puesto_b, linea(producto, 1, "5.00")))], puesto_a.id))
    assert tabla == [
        ["producto_id", "producto", "cantidad", "total_soles"],
        ["TOTAL", "", "0", "0.00"],
    ]


@pytest.mark.parametrize("identificador", ["10", 10, None, "no-es-un-uuid"])
def test_identificador_invalido_rechazado(exportar, identificador):
    with pytest.raises(ValueError, match="(?i)(identificador|puesto|uuid)"):
        exportar([], identificador)


def test_orden_por_importe_descendente_no_por_orden_de_entrada(exportar):
    puesto = crear_puesto(10)
    barato = crear_producto(101, "Perejil")
    caro = crear_producto(102, "Papa")
    medio = crear_producto(103, "Tomate")
    pedidos = [pedido(subpedido(puesto, linea(barato, 1, "1.00"),
                                     linea(medio, 2, "5.00"), linea(caro, 1, "20.00")))]
    tabla = filas(exportar(pedidos, puesto.id))
    assert [fila[1] for fila in tabla[1:-1]] == ["Papa", "Tomate", "Perejil"]


def test_desempate_por_nombre_y_despues_id(exportar):
    puesto = crear_puesto(10)
    uno = crear_producto(105, "Zanahoria")
    dos = crear_producto(103, "arroz")
    tres = crear_producto(102, "Arroz")
    pedidos = [pedido(subpedido(puesto,
        linea(uno, 1, "5.00"), linea(dos, 1, "5.00"), linea(tres, 1, "5.00")))]
    ids = [fila[0] for fila in filas(exportar(pedidos, puesto.id))[1:-1]]
    assert ids == [str(tres.id), str(dos.id), str(uno.id)]


def test_importe_decimal_exactamente_sin_errores_float(exportar):
    puesto = crear_puesto(10)
    producto = crear_producto(101, "Producto pequeño")
    pedidos = [pedido(subpedido(puesto, linea(producto, 3, "0.10"), linea(producto, 1, "0.20")))]
    tabla = filas(exportar(pedidos, puesto.id))
    assert tabla[-1] == ["TOTAL", "", "4", "0.50"]


def test_admite_iterable_y_no_modifica_lineas(exportar):
    puesto = crear_puesto(10)
    producto = crear_producto(101, "Tomate")
    pedido_unico = pedido(subpedido(puesto, linea(producto, 1, "3.50")))
    lineas_antes = list(pedido_unico.pedidos_puesto[0].lineas)
    tabla = filas(exportar(iter([pedido_unico]), puesto.id))
    assert tabla[-1] == ["TOTAL", "", "1", "3.50"]
    assert pedido_unico.pedidos_puesto[0].lineas == lineas_antes
