from fastapi import APIRouter, Body, status

from app.dependencies import PrestamoServiceDep
from app.models import PrestamoCreate, PrestamoDevolucion, PrestamoRead

router = APIRouter(prefix="/prestamos", tags=["Préstamos"])


@router.get("", response_model=list[PrestamoRead])
def listar_prestamos(service: PrestamoServiceDep):
    return service.listar()


@router.get("/{prestamo_id}", response_model=PrestamoRead)
def obtener_prestamo(prestamo_id: int, service: PrestamoServiceDep):
    return service.obtener(prestamo_id)


@router.post("", response_model=PrestamoRead, status_code=status.HTTP_201_CREATED)
def registrar_prestamo(datos: PrestamoCreate, service: PrestamoServiceDep):
    return service.registrar_prestamo(datos)


@router.post("/{prestamo_id}/devolucion", response_model=PrestamoRead)
def registrar_devolucion(
    prestamo_id: int,
    service: PrestamoServiceDep,
    datos: PrestamoDevolucion | None = Body(default=None),
):
    fecha = datos.fecha_devolucion if datos else None
    return service.registrar_devolucion(prestamo_id, fecha)
