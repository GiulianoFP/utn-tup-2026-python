from fastapi import APIRouter, Depends, status
from sqlmodel import Session

from database import get_session
from models import AutorCreate, AutorRead, AutorUpdate
from services import autores_service as svc

router = APIRouter(prefix="/autores", tags=["Autores"])


@router.post("", response_model=AutorRead, status_code=status.HTTP_201_CREATED)
def crear_autor(data: AutorCreate, session: Session = Depends(get_session)):
    return svc.crear_autor(session, data)


@router.get("", response_model=list[AutorRead])
def listar_autores(session: Session = Depends(get_session)):
    return svc.listar_autores(session)


@router.get("/{autor_id}", response_model=AutorRead)
def obtener_autor(autor_id: int, session: Session = Depends(get_session)):
    return svc.obtener_autor_o_404(session, autor_id)


@router.put("/{autor_id}", response_model=AutorRead)
def actualizar_autor(
    autor_id: int, data: AutorUpdate, session: Session = Depends(get_session)
):
    return svc.actualizar_autor(session, autor_id, data)


@router.delete("/{autor_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_autor(autor_id: int, session: Session = Depends(get_session)):
    svc.eliminar_autor(session, autor_id)