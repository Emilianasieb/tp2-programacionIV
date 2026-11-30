from app.models import Libro, LibroCreate, LibroUpdate
from app.models.excepciones import Conflicto, NoEncontrado
from app.repositories.autor_repository import AutorRepository
from app.repositories.libro_repository import LibroRepository
from app.repositories.prestamo_repository import PrestamoRepository


class LibroService:
    def __init__(
        self,
        libros: LibroRepository,
        autores: AutorRepository,
        prestamos: PrestamoRepository,
    ):
        self.libros = libros
        self.autores = autores
        self.prestamos = prestamos

    def listar(self, disponibles: bool | None = None) -> list[Libro]:
        return self.libros.listar(disponibles)

    def obtener(self, libro_id: int) -> Libro:
        """Regla 7: libro inexistente -> 404."""
        libro = self.libros.buscar_por_id(libro_id)
        if libro is None:
            raise NoEncontrado(f"Libro {libro_id} no encontrado")
        return libro

    def _validar_isbn_unico(self, isbn: str, excluir_id: int | None = None) -> None:
        """Regla 8: ISBN duplicado -> 409."""
        existente = self.libros.buscar_por_isbn(isbn)
        if existente is not None and existente.id != excluir_id:
            raise Conflicto(f"Ya existe un libro con ISBN {isbn}")

    def crear(self, datos: LibroCreate) -> Libro:
        self._validar_isbn_unico(datos.isbn)
        return self.libros.guardar(Libro.model_validate(datos))

    def actualizar(self, libro_id: int, datos: LibroUpdate) -> Libro:
        libro = self.obtener(libro_id)
        cambios = datos.model_dump(exclude_unset=True)
        if "isbn" in cambios:
            self._validar_isbn_unico(cambios["isbn"], excluir_id=libro_id)
        libro.sqlmodel_update(cambios)
        return self.libros.guardar(libro)

    def eliminar(self, libro_id: int) -> None:
        libro = self.obtener(libro_id)
        # Si el libro tiene préstamos, borrarlo dejaría préstamos apuntando a nada
        if self.prestamos.existe_para_libro(libro_id):
            raise Conflicto("No se puede borrar un libro que tiene préstamos registrados")
        self.libros.eliminar(libro)

    def asociar_autor(self, libro_id: int, autor_id: int) -> Libro:
        libro = self.obtener(libro_id)
        autor = self.autores.buscar_por_id(autor_id)
        if autor is None:
            raise NoEncontrado(f"Autor {autor_id} no encontrado")
        if self.libros.tiene_autor(libro_id, autor_id):
            raise Conflicto(f"El autor {autor_id} ya está asociado al libro {libro_id}")
        return self.libros.agregar_autor(libro, autor)
