"""Tests de la capa repositories: se prueban directo contra la base en memoria,
sin pasar por HTTP ni por los services."""
from datetime import date

from app.models import Autor, Libro, Prestamo, Socio
from app.repositories.autor_repository import AutorRepository
from app.repositories.libro_repository import LibroRepository
from app.repositories.prestamo_repository import PrestamoRepository
from app.repositories.socio_repository import SocioRepository


def test_guardar_asigna_id_y_buscar_por_id(session):
    repo = AutorRepository(session)
    autor = repo.guardar(Autor(nombre="Borges"))
    assert autor.id is not None
    assert repo.buscar_por_id(autor.id).nombre == "Borges"
    assert repo.buscar_por_id(999) is None


def test_libro_buscar_por_isbn_y_filtro_disponibles(session):
    repo = LibroRepository(session)
    repo.guardar(Libro(titulo="A", isbn="111", stock=2))
    repo.guardar(Libro(titulo="B", isbn="222", stock=0))

    assert repo.buscar_por_isbn("111").titulo == "A"
    assert repo.buscar_por_isbn("999") is None
    assert [l.titulo for l in repo.listar(disponibles=True)] == ["A"]
    assert [l.titulo for l in repo.listar(disponibles=False)] == ["B"]
    assert len(repo.listar()) == 2


def test_libro_tiene_autor(session):
    libros, autores = LibroRepository(session), AutorRepository(session)
    libro = libros.guardar(Libro(titulo="A", isbn="1", stock=1))
    autor = autores.guardar(Autor(nombre="X"))
    assert not libros.tiene_autor(libro.id, autor.id)
    libros.agregar_autor(libro, autor)
    assert libros.tiene_autor(libro.id, autor.id)


def test_socio_buscar_por_email(session):
    repo = SocioRepository(session)
    repo.guardar(Socio(nombre="Ana", email="ana@mail.com"))
    assert repo.buscar_por_email("ana@mail.com").nombre == "Ana"
    assert repo.buscar_por_email("otro@mail.com") is None


def test_prestamo_consultas_por_socio_y_libro(session):
    socio = SocioRepository(session).guardar(Socio(nombre="Ana", email="ana@mail.com"))
    libro = LibroRepository(session).guardar(Libro(titulo="A", isbn="1", stock=5))
    repo = PrestamoRepository(session)
    dia = date(2026, 11, 1)

    def nuevo(devuelto: bool) -> Prestamo:
        p = Prestamo(socio_id=socio.id, libro_id=libro.id, fecha_prestamo=dia,
                     fecha_vencimiento=dia, fecha_devolucion=dia if devuelto else None)
        return repo.guardar_con_libro(p, libro)

    assert not repo.existe_para_socio(socio.id)
    nuevo(devuelto=False)
    nuevo(devuelto=False)
    nuevo(devuelto=True)

    assert repo.contar_activos_por_socio(socio.id) == 2
    assert len(repo.listar_por_socio(socio.id, activos=True)) == 2
    assert len(repo.listar_por_socio(socio.id, activos=False)) == 1
    assert repo.existe_para_socio(socio.id)
    assert repo.existe_para_libro(libro.id)
    assert not repo.existe_para_libro(999)
