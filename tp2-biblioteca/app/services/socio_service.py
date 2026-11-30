from app.models import Prestamo, Socio, SocioCreate, SocioUpdate
from app.models.excepciones import Conflicto, NoEncontrado
from app.repositories.prestamo_repository import PrestamoRepository
from app.repositories.socio_repository import SocioRepository


class SocioService:
    def __init__(self, socios: SocioRepository, prestamos: PrestamoRepository):
        self.socios = socios
        self.prestamos = prestamos

    def listar(self) -> list[Socio]:
        return self.socios.listar()

    def obtener(self, socio_id: int) -> Socio:
        """Regla 7: socio inexistente -> 404."""
        socio = self.socios.buscar_por_id(socio_id)
        if socio is None:
            raise NoEncontrado(f"Socio {socio_id} no encontrado")
        return socio

    def _validar_email_unico(self, email: str, excluir_id: int | None = None) -> None:
        """Regla 8: email duplicado -> 409."""
        existente = self.socios.buscar_por_email(email)
        if existente is not None and existente.id != excluir_id:
            raise Conflicto(f"Ya existe un socio con email {email}")

    def crear(self, datos: SocioCreate) -> Socio:
        self._validar_email_unico(datos.email)
        return self.socios.guardar(Socio.model_validate(datos))

    def actualizar(self, socio_id: int, datos: SocioUpdate) -> Socio:
        socio = self.obtener(socio_id)
        cambios = datos.model_dump(exclude_unset=True)
        if "email" in cambios:
            self._validar_email_unico(cambios["email"], excluir_id=socio_id)
        socio.sqlmodel_update(cambios)
        return self.socios.guardar(socio)

    def eliminar(self, socio_id: int) -> None:
        socio = self.obtener(socio_id)
        if self.prestamos.existe_para_socio(socio_id):
            raise Conflicto(
                "No se puede borrar un socio con préstamos registrados; "
                "se puede marcar como inactivo"
            )
        self.socios.eliminar(socio)

    def prestamos_del_socio(self, socio_id: int, activos: bool | None = None) -> list[Prestamo]:
        self.obtener(socio_id)  # 404 si el socio no existe
        return self.prestamos.listar_por_socio(socio_id, activos)
