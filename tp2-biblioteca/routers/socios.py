from typing import Optional
from fastapi import APIRouter, Depends, status
from sqlmodel import Session

from database import get_session
from models import PrestamoRead, SocioCreate, SocioRead, SocioUpdate
from services import socios_service as svc

router = APIRouter(prefix="/socios", tags=["Socios"])


@router.post("", response_model=SocioRead, status_code=status.HTTP_201_CREATED)
def crear_socio(data: SocioCreate, session: Session = Depends(get_session)):
    return svc.crear_socio(session, data)


@router.get("", response_model=list[SocioRead])
def listar_socios(session: Session = Depends(get_session)):
    return svc.listar_socios(session)


@router.get("/{socio_id}", response_model=SocioRead)
def obtener_socio(socio_id: int, session: Session = Depends(get_session)):
    return svc.obtener_socio_o_404(session, socio_id)


@router.put("/{socio_id}", response_model=SocioRead)
def actualizar_socio(
    socio_id: int, data: SocioUpdate, session: Session = Depends(get_session)
):
    return svc.actualizar_socio(session, socio_id, data)


@router.delete("/{socio_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_socio(socio_id: int, session: Session = Depends(get_session)):
    svc.eliminar_socio(session, socio_id)


@router.get("/{socio_id}/prestamos", response_model=list[PrestamoRead])
def listar_prestamos_de_socio(
    socio_id: int,
    activos: Optional[bool] = None,
    session: Session = Depends(get_session),
):
    return svc.listar_prestamos_socio(session, socio_id, activos=activos)