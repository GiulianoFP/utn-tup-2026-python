from typing import Optional
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from models import Libro, LibroCreate, LibroUpdate
from services.autores_service import obtener_autor_o_404


def crear_libro(session: Session, data: LibroCreate) -> Libro:
    libro = Libro.model_validate(data)
    session.add(libro)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un libro con ese ISBN",
        )
    session.refresh(libro)
    return libro


def listar_libros(session: Session, disponibles: Optional[bool] = None) -> list[Libro]:
    query = select(Libro)
    if disponibles is True:
        query = query.where(Libro.stock > 0)
    return list(session.exec(query).all())


def obtener_libro_o_404(session: Session, libro_id: int) -> Libro:
    libro = session.get(Libro, libro_id)
    if not libro:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Libro no encontrado",
        )
    return libro


def actualizar_libro(session: Session, libro_id: int, data: LibroUpdate) -> Libro:
    libro = obtener_libro_o_404(session, libro_id)
    cambios = data.model_dump(exclude_unset=True)
    for campo, valor in cambios.items():
        setattr(libro, campo, valor)
    session.add(libro)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un libro con ese ISBN",
        )
    session.refresh(libro)
    return libro


def eliminar_libro(session: Session, libro_id: int) -> None:
    libro = obtener_libro_o_404(session, libro_id)
    session.delete(libro)
    session.commit()


def asociar_autor_a_libro(session: Session, libro_id: int, autor_id: int) -> Libro:
    libro = obtener_libro_o_404(session, libro_id)
    autor = obtener_autor_o_404(session, autor_id)
    if autor not in libro.autores:
        libro.autores.append(autor)
        session.add(libro)
        session.commit()
        session.refresh(libro)
    return libro