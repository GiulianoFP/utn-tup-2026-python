from typing import Optional
from fastapi import HTTPException, status
from sqlmodel import Session

from models import Libro, LibroCreate, LibroUpdate
from repositories import libros_repository
from services.autores_service import obtener_autor_o_404


def crear_libro(session: Session, data: LibroCreate) -> Libro:
    # Regla 8: ISBN duplicado -> 409
    if libros_repository.buscar_por_isbn(session, data.isbn):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un libro con ese ISBN",
        )
    libro = Libro.model_validate(data)
    return libros_repository.guardar(session, libro)


def listar_libros(session: Session, disponibles: Optional[bool] = None) -> list[Libro]:
    return libros_repository.listar(session, solo_disponibles=disponibles is True)


def obtener_libro_o_404(session: Session, libro_id: int) -> Libro:
    libro = libros_repository.obtener_por_id(session, libro_id)
    if not libro:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Libro no encontrado",
        )
    return libro


def actualizar_libro(session: Session, libro_id: int, data: LibroUpdate) -> Libro:
    libro = obtener_libro_o_404(session, libro_id)

    # Regla 8: si cambia el ISBN, no puede ser el de otro libro
    if data.isbn is not None:
        otro_libro = libros_repository.buscar_por_isbn(session, data.isbn)
        if otro_libro and otro_libro.id != libro_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Ya existe un libro con ese ISBN",
            )

    cambios = data.model_dump(exclude_unset=True)
    for campo, valor in cambios.items():
        setattr(libro, campo, valor)
    return libros_repository.guardar(session, libro)


def eliminar_libro(session: Session, libro_id: int) -> None:
    libro = obtener_libro_o_404(session, libro_id)
    libros_repository.eliminar(session, libro)


def asociar_autor_a_libro(session: Session, libro_id: int, autor_id: int) -> Libro:
    libro = obtener_libro_o_404(session, libro_id)
    autor = obtener_autor_o_404(session, autor_id)
    if autor not in libro.autores:
        libro.autores.append(autor)
        libro = libros_repository.guardar(session, libro)
    return libro
