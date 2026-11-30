"""Reglas de negocio de los préstamos (reglas 1 a 7 de la consigna)."""
from datetime import date, timedelta

from app.models import Prestamo, PrestamoCreate
from app.models.excepciones import Conflicto, NoEncontrado, Prohibido
from app.repositories.libro_repository import LibroRepository
from app.repositories.prestamo_repository import PrestamoRepository
from app.repositories.socio_repository import SocioRepository

MAX_PRESTAMOS_ACTIVOS = 3   # Regla 1
DIAS_DE_PLAZO = 14          # Regla 4
MULTA_POR_DIA = 100         # Regla 5


def calcular_multa(fecha_vencimiento: date, fecha_devolucion: date) -> int:
    """Regla 5: $100 por cada día de atraso; 0 si se devolvió a tiempo."""
    dias_atraso = (fecha_devolucion - fecha_vencimiento).days
    return max(dias_atraso, 0) * MULTA_POR_DIA


class PrestamoService:
    def __init__(
        self,
        prestamos: PrestamoRepository,
        socios: SocioRepository,
        libros: LibroRepository,
    ):
        self.prestamos = prestamos
        self.socios = socios
        self.libros = libros

    def listar(self) -> list[Prestamo]:
        return self.prestamos.listar()

    def obtener(self, prestamo_id: int) -> Prestamo:
        prestamo = self.prestamos.buscar_por_id(prestamo_id)
        if prestamo is None:
            raise NoEncontrado(f"Préstamo {prestamo_id} no encontrado")
        return prestamo

    def registrar_prestamo(self, datos: PrestamoCreate) -> Prestamo:
        # Regla 7: socio y libro tienen que existir (404)
        socio = self.socios.buscar_por_id(datos.socio_id)
        if socio is None:
            raise NoEncontrado(f"Socio {datos.socio_id} no encontrado")
        libro = self.libros.buscar_por_id(datos.libro_id)
        if libro is None:
            raise NoEncontrado(f"Libro {datos.libro_id} no encontrado")

        # Regla 3: socio inactivo -> 403
        if not socio.activo:
            raise Prohibido("El socio está inactivo y no puede pedir préstamos")

        # Regla 1: máximo 3 préstamos activos -> 409
        if self.prestamos.contar_activos_por_socio(socio.id) >= MAX_PRESTAMOS_ACTIVOS:
            raise Conflicto(f"El socio ya tiene {MAX_PRESTAMOS_ACTIVOS} préstamos activos")

        # Regla 2: sin stock -> 409; si hay, se descuenta 1
        if libro.stock <= 0:
            raise Conflicto("El libro no tiene stock disponible")
        libro.stock -= 1

        # Regla 4: el vencimiento es 14 días después del préstamo
        fecha_prestamo = datos.fecha_prestamo or date.today()
        prestamo = Prestamo(
            socio_id=socio.id,
            libro_id=libro.id,
            fecha_prestamo=fecha_prestamo,
            fecha_vencimiento=fecha_prestamo + timedelta(days=DIAS_DE_PLAZO),
        )
        # El préstamo y el nuevo stock se guardan juntos (una sola transacción)
        return self.prestamos.guardar_con_libro(prestamo, libro)

    def registrar_devolucion(
        self, prestamo_id: int, fecha_devolucion: date | None = None
    ) -> Prestamo:
        prestamo = self.obtener(prestamo_id)  # Regla 7

        # Regla 6: no se devuelve dos veces -> 409
        if prestamo.fecha_devolucion is not None:
            raise Conflicto("El préstamo ya fue devuelto")

        fecha = fecha_devolucion or date.today()
        if fecha < prestamo.fecha_prestamo:
            raise Conflicto("La fecha de devolución no puede ser anterior a la del préstamo")

        # Regla 5: se repone el stock y se calcula la multa
        prestamo.fecha_devolucion = fecha
        prestamo.multa = calcular_multa(prestamo.fecha_vencimiento, fecha)
        libro = self.libros.buscar_por_id(prestamo.libro_id)
        libro.stock += 1
        return self.prestamos.guardar_con_libro(prestamo, libro)
