from fastapi import HTTPException, status
from sqlmodel import Session, select

from models import Autor, AutorCreate, AutorUpdate


def crear_autor(session: Session, data: AutorCreate) -> Autor:
    autor = Autor.model_validate(data)
    session.add(autor)
    session.commit()
    session.refresh(autor)
    return autor


def listar_autores(session: Session) -> list[Autor]:
    return list(session.exec(select(Autor)).all())


def obtener_autor_o_404(session: Session, autor_id: int) -> Autor:
    autor = session.get(Autor, autor_id)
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
    session.add(autor)
    session.commit()
    session.refresh(autor)
    return autor


def eliminar_autor(session: Session, autor_id: int) -> None:
    autor = obtener_autor_o_404(session, autor_id)
    session.delete(autor)
    session.commit()