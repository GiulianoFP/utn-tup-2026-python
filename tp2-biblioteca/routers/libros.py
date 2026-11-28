from typing import Optional
from fastapi import APIRouter, Depends, status
from sqlmodel import Session

from database import get_session
from models import LibroCreate, LibroRead, LibroUpdate
from services import libros_service as svc

router = APIRouter(prefix="/libros", tags=["Libros"])


@router.post("", response_model=LibroRead, status_code=status.HTTP_201_CREATED)
def crear_libro(data: LibroCreate, session: Session = Depends(get_session)):
    return svc.crear_libro(session, data)


@router.get("", response_model=list[LibroRead])
def listar_libros(
    disponibles: Optional[bool] = None, session: Session = Depends(get_session)
):
    return svc.listar_libros(session, disponibles=disponibles)


@router.get("/{libro_id}", response_model=LibroRead)
def obtener_libro(libro_id: int, session: Session = Depends(get_session)):
    return svc.obtener_libro_o_404(session, libro_id)


@router.put("/{libro_id}", response_model=LibroRead)
def actualizar_libro(
    libro_id: int, data: LibroUpdate, session: Session = Depends(get_session)
):
    return svc.actualizar_libro(session, libro_id, data)


@router.delete("/{libro_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_libro(libro_id: int, session: Session = Depends(get_session)):
    svc.eliminar_libro(session, libro_id)


@router.post("/{libro_id}/autores/{autor_id}", response_model=LibroRead)
def asociar_autor(
    libro_id: int, autor_id: int, session: Session = Depends(get_session)
):
    return svc.asociar_autor_a_libro(session, libro_id, autor_id)