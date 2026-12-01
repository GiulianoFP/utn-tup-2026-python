from typing import Optional
from sqlmodel import Session, select

from models import Libro


def guardar(session: Session, libro: Libro) -> Libro:
    session.add(libro)
    session.commit()
    session.refresh(libro)
    return libro


def listar(session: Session, solo_disponibles: bool = False) -> list[Libro]:
    query = select(Libro)
    if solo_disponibles:
        query = query.where(Libro.stock > 0)
    return list(session.exec(query).all())


def obtener_por_id(session: Session, libro_id: int) -> Optional[Libro]:
    return session.get(Libro, libro_id)


def buscar_por_isbn(session: Session, isbn: str) -> Optional[Libro]:
    return session.exec(select(Libro).where(Libro.isbn == isbn)).first()


def eliminar(session: Session, libro: Libro) -> None:
    session.delete(libro)
    session.commit()
