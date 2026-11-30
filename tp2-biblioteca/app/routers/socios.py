from fastapi import APIRouter, Query, status

from app.dependencies import SocioServiceDep
from app.models import PrestamoRead, SocioCreate, SocioRead, SocioUpdate

router = APIRouter(prefix="/socios", tags=["Socios"])


@router.get("", response_model=list[SocioRead])
def listar_socios(service: SocioServiceDep):
    return service.listar()


@router.get("/{socio_id}", response_model=SocioRead)
def obtener_socio(socio_id: int, service: SocioServiceDep):
    return service.obtener(socio_id)


@router.post("", response_model=SocioRead, status_code=status.HTTP_201_CREATED)
def crear_socio(datos: SocioCreate, service: SocioServiceDep):
    return service.crear(datos)


@router.patch("/{socio_id}", response_model=SocioRead)
def actualizar_socio(socio_id: int, datos: SocioUpdate, service: SocioServiceDep):
    return service.actualizar(socio_id, datos)


@router.delete("/{socio_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_socio(socio_id: int, service: SocioServiceDep):
    service.eliminar(socio_id)


@router.get("/{socio_id}/prestamos", response_model=list[PrestamoRead])
def prestamos_del_socio(
    socio_id: int,
    service: SocioServiceDep,
    activos: bool | None = Query(default=None, description="true = solo préstamos sin devolver"),
):
    return service.prestamos_del_socio(socio_id, activos)
