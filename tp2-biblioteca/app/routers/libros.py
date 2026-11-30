from fastapi import APIRouter, Query, status

from app.dependencies import LibroServiceDep
from app.models import LibroConAutores, LibroCreate, LibroUpdate

router = APIRouter(prefix="/libros", tags=["Libros"])


@router.get("", response_model=list[LibroConAutores])
def listar_libros(
    service: LibroServiceDep,
    disponibles: bool | None = Query(default=None, description="true = solo libros con stock > 0"),
):
    return service.listar(disponibles)


@router.get("/{libro_id}", response_model=LibroConAutores)
def obtener_libro(libro_id: int, service: LibroServiceDep):
    return service.obtener(libro_id)


@router.post("", response_model=LibroConAutores, status_code=status.HTTP_201_CREATED)
def crear_libro(datos: LibroCreate, service: LibroServiceDep):
    return service.crear(datos)


@router.patch("/{libro_id}", response_model=LibroConAutores)
def actualizar_libro(libro_id: int, datos: LibroUpdate, service: LibroServiceDep):
    return service.actualizar(libro_id, datos)


@router.delete("/{libro_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_libro(libro_id: int, service: LibroServiceDep):
    service.eliminar(libro_id)


@router.post(
    "/{libro_id}/autores/{autor_id}",
    response_model=LibroConAutores,
    status_code=status.HTTP_201_CREATED,
)
def asociar_autor(libro_id: int, autor_id: int, service: LibroServiceDep):
    return service.asociar_autor(libro_id, autor_id)
