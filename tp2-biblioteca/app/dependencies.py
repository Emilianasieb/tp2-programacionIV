"""Inyección de dependencias: cómo se arma cada service.

Por cada request FastAPI abre UNA sesión (get_session), crea los
repositories con esa sesión y se los pasa al service. Los routers
reciben el service ya armado (por ejemplo `service: LibroServiceDep`),
así que ni el router ni el service tocan la sesión.
"""
from typing import Annotated

from fastapi import Depends
from sqlmodel import Session

from app.repositories.autor_repository import AutorRepository
from app.repositories.database import get_session
from app.repositories.libro_repository import LibroRepository
from app.repositories.prestamo_repository import PrestamoRepository
from app.repositories.socio_repository import SocioRepository
from app.services.autor_service import AutorService
from app.services.libro_service import LibroService
from app.services.prestamo_service import PrestamoService
from app.services.socio_service import SocioService

SessionDep = Annotated[Session, Depends(get_session)]


def get_autor_service(session: SessionDep) -> AutorService:
    return AutorService(AutorRepository(session))


def get_libro_service(session: SessionDep) -> LibroService:
    return LibroService(
        LibroRepository(session), AutorRepository(session), PrestamoRepository(session)
    )


def get_socio_service(session: SessionDep) -> SocioService:
    return SocioService(SocioRepository(session), PrestamoRepository(session))


def get_prestamo_service(session: SessionDep) -> PrestamoService:
    return PrestamoService(
        PrestamoRepository(session), SocioRepository(session), LibroRepository(session)
    )


AutorServiceDep = Annotated[AutorService, Depends(get_autor_service)]
LibroServiceDep = Annotated[LibroService, Depends(get_libro_service)]
SocioServiceDep = Annotated[SocioService, Depends(get_socio_service)]
PrestamoServiceDep = Annotated[PrestamoService, Depends(get_prestamo_service)]
