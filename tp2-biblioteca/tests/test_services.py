"""Tests unitarios de un service con repositories FALSOS (en memoria).

Demuestran que la lógica de negocio no depende de la base de datos:
el service funciona igual con cualquier objeto que tenga los mismos métodos.
"""
from datetime import date

import pytest

from app.models import Libro, PrestamoCreate, Socio
from app.models.excepciones import Conflicto, Prohibido
from app.services.prestamo_service import PrestamoService


class SociosFalsos:
    def __init__(self, *socios):
        self.datos = {s.id: s for s in socios}

    def buscar_por_id(self, socio_id):
        return self.datos.get(socio_id)


class LibrosFalsos(SociosFalsos):
    pass


class PrestamosFalsos:
    def __init__(self, activos=0):
        self.activos = activos
        self.guardados = []

    def contar_activos_por_socio(self, socio_id):
        return self.activos

    def guardar_con_libro(self, prestamo, libro):
        self.guardados.append(prestamo)
        return prestamo


def armar(activo=True, stock=1, activos=0):
    socio = Socio(id=1, nombre="Ana", email="a@a.com", activo=activo)
    libro = Libro(id=1, titulo="A", isbn="1", stock=stock)
    prestamos = PrestamosFalsos(activos)
    return PrestamoService(prestamos, SociosFalsos(socio), LibrosFalsos(libro)), prestamos, libro


def test_presta_descuenta_stock_y_calcula_vencimiento():
    service, prestamos, libro = armar()
    p = service.registrar_prestamo(PrestamoCreate(socio_id=1, libro_id=1,
                                                  fecha_prestamo=date(2026, 11, 1)))
    assert p.fecha_vencimiento == date(2026, 11, 15)
    assert libro.stock == 0
    assert prestamos.guardados == [p]


def test_reglas_de_error_sin_base_de_datos():
    with pytest.raises(Prohibido):
        armar(activo=False)[0].registrar_prestamo(PrestamoCreate(socio_id=1, libro_id=1))
    with pytest.raises(Conflicto):
        armar(activos=3)[0].registrar_prestamo(PrestamoCreate(socio_id=1, libro_id=1))
    with pytest.raises(Conflicto):
        armar(stock=0)[0].registrar_prestamo(PrestamoCreate(socio_id=1, libro_id=1))
