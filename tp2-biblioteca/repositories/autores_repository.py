from typing import Optional
from sqlmodel import Session, select

from models import Autor


def guardar(session: Session, autor: Autor) -> Autor:
    session.add(autor)
    session.commit()
    session.refresh(autor)
    return autor


def listar(session: Session) -> list[Autor]:
    return list(session.exec(select(Autor)).all())


def obtener_por_id(session: Session, autor_id: int) -> Optional[Autor]:
    return session.get(Autor, autor_id)


def eliminar(session: Session, autor: Autor) -> None:
    session.delete(autor)
    session.commit()
