from typing import Optional
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from models import Prestamo, Socio, SocioCreate, SocioUpdate


def crear_socio(session: Session, data: SocioCreate) -> Socio:
    socio = Socio.model_validate(data)
    session.add(socio)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un socio con ese email",
        )
    session.refresh(socio)
    return socio


def listar_socios(session: Session) -> list[Socio]:
    return list(session.exec(select(Socio)).all())


def obtener_socio_o_404(session: Session, socio_id: int) -> Socio:
    socio = session.get(Socio, socio_id)
    if not socio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Socio no encontrado",
        )
    return socio


def actualizar_socio(session: Session, socio_id: int, data: SocioUpdate) -> Socio:
    socio = obtener_socio_o_404(session, socio_id)
    cambios = data.model_dump(exclude_unset=True)
    for campo, valor in cambios.items():
        setattr(socio, campo, valor)
    session.add(socio)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un socio con ese email",
        )
    session.refresh(socio)
    return socio


def eliminar_socio(session: Session, socio_id: int) -> None:
    socio = obtener_socio_o_404(session, socio_id)
    session.delete(socio)
    session.commit()


def listar_prestamos_socio(
    session: Session, socio_id: int, activos: Optional[bool] = None
) -> list[Prestamo]:
    obtener_socio_o_404(session, socio_id)
    query = select(Prestamo).where(Prestamo.socio_id == socio_id)
    if activos is True:
        query = query.where(Prestamo.fecha_devolucion.is_(None))  # type: ignore[union-attr]
    elif activos is False:
        query = query.where(Prestamo.fecha_devolucion.is_not(None))  # type: ignore[union-attr]
    return list(session.exec(query).all())