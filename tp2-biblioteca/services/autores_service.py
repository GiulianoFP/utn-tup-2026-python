from fastapi import HTTPException, status
from sqlmodel import Session

from models import Autor, AutorCreate, AutorUpdate
from repositories import autores_repository


def crear_autor(session: Session, data: AutorCreate) -> Autor:
    autor = Autor.model_validate(data)
    return autores_repository.guardar(session, autor)


def listar_autores(session: Session) -> list[Autor]:
    return autores_repository.listar(session)


def obtener_autor_o_404(session: Session, autor_id: int) -> Autor:
    autor = autores_repository.obtener_por_id(session, autor_id)
    if not autor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Autor no encontrado",
        )
    return autor


def actualizar_autor(session: Session, autor_id: int, data: AutorUpdate) -> Autor:
    autor = obtener_autor_o_404(session, autor_id)
    cambios = data.model_dump(exclude_unset=True)
    for campo, valor in cambios.items():
        setattr(autor, campo, valor)
    return autores_repository.guardar(session, autor)


def eliminar_autor(session: Session, autor_id: int) -> None:
    autor = obtener_autor_o_404(session, autor_id)
    autores_repository.eliminar(session, autor)
