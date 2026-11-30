from app.models import Autor, AutorCreate, AutorUpdate
from app.models.excepciones import NoEncontrado
from app.repositories.autor_repository import AutorRepository


class AutorService:
    def __init__(self, autores: AutorRepository):
        self.autores = autores

    def listar(self) -> list[Autor]:
        return self.autores.listar()

    def obtener(self, autor_id: int) -> Autor:
        """Regla 7: autor inexistente -> 404."""
        autor = self.autores.buscar_por_id(autor_id)
        if autor is None:
            raise NoEncontrado(f"Autor {autor_id} no encontrado")
        return autor

    def crear(self, datos: AutorCreate) -> Autor:
        return self.autores.guardar(Autor.model_validate(datos))

    def actualizar(self, autor_id: int, datos: AutorUpdate) -> Autor:
        autor = self.obtener(autor_id)
        autor.sqlmodel_update(datos.model_dump(exclude_unset=True))
        return self.autores.guardar(autor)

    def eliminar(self, autor_id: int) -> None:
        self.autores.eliminar(self.obtener(autor_id))
