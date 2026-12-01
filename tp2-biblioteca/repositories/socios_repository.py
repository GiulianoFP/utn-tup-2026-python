from typing import Optional
from sqlmodel import Session, select

from models import Socio


def guardar(session: Session, socio: Socio) -> Socio:
    session.add(socio)
    session.commit()
    session.refresh(socio)
    return socio


def listar(session: Session) -> list[Socio]:
    return list(session.exec(select(Socio)).all())


def obtener_por_id(session: Session, socio_id: int) -> Optional[Socio]:
    return session.get(Socio, socio_id)


def buscar_por_email(session: Session, email: str) -> Optional[Socio]:
    return session.exec(select(Socio).where(Socio.email == email)).first()


def eliminar(session: Session, socio: Socio) -> None:
    session.delete(socio)
    session.commit()
