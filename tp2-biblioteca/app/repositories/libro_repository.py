from sqlmodel import Session, select

from app.models import Autor, Libro, LibroAutor


class LibroRepository:
    def __init__(self, session: Session):
        self.session = session

    def listar(self, disponibles: bool | None = None) -> list[Libro]:
        consulta = select(Libro)
        if disponibles is True:
            consulta = consulta.where(Libro.stock > 0)
        elif disponibles is False:
            consulta = consulta.where(Libro.stock == 0)
        return list(self.session.exec(consulta).all())

    def buscar_por_id(self, libro_id: int) -> Libro | None:
        return self.session.get(Libro, libro_id)

    def buscar_por_isbn(self, isbn: str) -> Libro | None:
        return self.session.exec(select(Libro).where(Libro.isbn == isbn)).first()

    def guardar(self, libro: Libro) -> Libro:
        self.session.add(libro)
        self.session.commit()
        self.session.refresh(libro)
        return libro

    def eliminar(self, libro: Libro) -> None:
        libro.autores = []  # borra sus filas de libro_autor
        self.session.delete(libro)
        self.session.commit()

    def tiene_autor(self, libro_id: int, autor_id: int) -> bool:
        """True si el par (libro, autor) ya existe en la tabla intermedia."""
        return self.session.get(LibroAutor, (libro_id, autor_id)) is not None

    def agregar_autor(self, libro: Libro, autor: Autor) -> Libro:
        libro.autores.append(autor)  # inserta una fila en libro_autor
        return self.guardar(libro)
