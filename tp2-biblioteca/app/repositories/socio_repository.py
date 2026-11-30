from sqlmodel import Session, select

from app.models import Socio


class SocioRepository:
    def __init__(self, session: Session):
        self.session = session

    def listar(self) -> list[Socio]:
        return list(self.session.exec(select(Socio)).all())

    def buscar_por_id(self, socio_id: int) -> Socio | None:
        return self.session.get(Socio, socio_id)

    def buscar_por_email(self, email: str) -> Socio | None:
        return self.session.exec(select(Socio).where(Socio.email == email)).first()

    def guardar(self, socio: Socio) -> Socio:
        self.session.add(socio)
        self.session.commit()
        self.session.refresh(socio)
        return socio

    def eliminar(self, socio: Socio) -> None:
        self.session.delete(socio)
        self.session.commit()
