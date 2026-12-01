from typing import Optional
from fastapi import HTTPException, status
from sqlmodel import Session

from models import Prestamo, Socio, SocioCreate, SocioUpdate
from repositories import prestamos_repository, socios_repository


def crear_socio(session: Session, data: SocioCreate) -> Socio:
    # Regla 8: email duplicado -> 409
    if socios_repository.buscar_por_email(session, data.email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un socio con ese email",
        )
    socio = Socio.model_validate(data)
    return socios_repository.guardar(session, socio)


def listar_socios(session: Session) -> list[Socio]:
    return socios_repository.listar(session)


def obtener_socio_o_404(session: Session, socio_id: int) -> Socio:
    socio = socios_repository.obtener_por_id(session, socio_id)
    if not socio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Socio no encontrado",
        )
    return socio


def actualizar_socio(session: Session, socio_id: int, data: SocioUpdate) -> Socio:
    socio = obtener_socio_o_404(session, socio_id)

    # Regla 8: si cambia el email, no puede ser el de otro socio
    if data.email is not None:
        otro_socio = socios_repository.buscar_por_email(session, data.email)
        if otro_socio and otro_socio.id != socio_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Ya existe un socio con ese email",
            )

    cambios = data.model_dump(exclude_unset=True)
    for campo, valor in cambios.items():
        setattr(socio, campo, valor)
    return socios_repository.guardar(session, socio)


def eliminar_socio(session: Session, socio_id: int) -> None:
    socio = obtener_socio_o_404(session, socio_id)
    socios_repository.eliminar(session, socio)


def listar_prestamos_socio(
    session: Session, socio_id: int, activos: Optional[bool] = None
) -> list[Prestamo]:
    obtener_socio_o_404(session, socio_id)
    return prestamos_repository.listar_por_socio(session, socio_id, activos=activos)
