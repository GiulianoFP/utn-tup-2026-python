from fastapi import APIRouter, Depends, status
from sqlmodel import Session

from database import get_session
from models import PrestamoCreate, PrestamoRead
from services import prestamos_service as svc

router = APIRouter(prefix="/prestamos", tags=["Préstamos"])


@router.post("", response_model=PrestamoRead, status_code=status.HTTP_201_CREATED)
def crear_prestamo(data: PrestamoCreate, session: Session = Depends(get_session)):
    return svc.registrar_prestamo(session, socio_id=data.socio_id, libro_id=data.libro_id)


@router.post("/{prestamo_id}/devolucion", response_model=PrestamoRead)
def devolver_prestamo(prestamo_id: int, session: Session = Depends(get_session)):
    return svc.registrar_devolucion(session, prestamo_id=prestamo_id)