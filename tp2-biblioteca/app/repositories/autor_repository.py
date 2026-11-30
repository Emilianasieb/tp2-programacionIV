from sqlmodel import Session, select

from app.models import Autor


class AutorRepository:
    def __init__(self, session: Session):
        self.session = session

    def listar(self) -> list[Autor]:
        return list(self.session.exec(select(Autor)).all())

    def buscar_por_id(self, autor_id: int) -> Autor | None:
        return self.session.get(Autor, autor_id)

    def guardar(self, autor: Autor) -> Autor:
        """Inserta o actualiza el autor y devuelve la versión guardada (con id)."""
        self.session.add(autor)
        self.session.commit()
        self.session.refresh(autor)
        return autor

    def eliminar(self, autor: Autor) -> None:
        autor.libros = []  # borra sus filas de libro_autor
        self.session.delete(autor)
        self.session.commit()
