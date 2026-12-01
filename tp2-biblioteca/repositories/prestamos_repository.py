from typing import Optional
from sqlmodel import Session, select

from models import Libro, Prestamo


def guardar_prestamo_y_libro(session: Session, prestamo: Prestamo, libro: Libro) -> Prestamo:
    # Se guardan juntos porque al prestar o devolver tambien cambia el stock del libro
    session.add(prestamo)
    session.add(libro)
    session.commit()
    session.refresh(prestamo)
    return prestamo


def obtener_por_id(session: Session, prestamo_id: int) -> Optional[Prestamo]:
    return session.get(Prestamo, prestamo_id)


def listar_por_socio(
    session: Session, socio_id: int, activos: Optional[bool] = None
) -> list[Prestamo]:
    query = select(Prestamo).where(Prestamo.socio_id == socio_id)
    if activos is True:
        query = query.where(Prestamo.fecha_devolucion.is_(None))  # type: ignore[union-attr]
    elif activos is False:
        query = query.where(Prestamo.fecha_devolucion.is_not(None))  # type: ignore[union-attr]
    return list(session.exec(query).all())
