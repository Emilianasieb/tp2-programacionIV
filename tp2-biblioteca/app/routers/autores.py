from fastapi import APIRouter, status

from app.dependencies import AutorServiceDep
from app.models import AutorCreate, AutorRead, AutorUpdate

router = APIRouter(prefix="/autores", tags=["Autores"])


@router.get("", response_model=list[AutorRead])
def listar_autores(service: AutorServiceDep):
    return service.listar()


@router.get("/{autor_id}", response_model=AutorRead)
def obtener_autor(autor_id: int, service: AutorServiceDep):
    return service.obtener(autor_id)


@router.post("", response_model=AutorRead, status_code=status.HTTP_201_CREATED)
def crear_autor(datos: AutorCreate, service: AutorServiceDep):
    return service.crear(datos)


@router.patch("/{autor_id}", response_model=AutorRead)
def actualizar_autor(autor_id: int, datos: AutorUpdate, service: AutorServiceDep):
    return service.actualizar(autor_id, datos)


@router.delete("/{autor_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_autor(autor_id: int, service: AutorServiceDep):
    service.eliminar(autor_id)
