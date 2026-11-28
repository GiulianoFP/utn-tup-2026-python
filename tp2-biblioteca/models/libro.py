from typing import TYPE_CHECKING, Optional
from sqlmodel import Field, Relationship, SQLModel

from models.autor import Autor, AutorRead
from models.libro_autor import LibroAutor

if TYPE_CHECKING:
    from models.prestamo import Prestamo


class LibroBase(SQLModel):
    titulo: str
    isbn: str = Field(unique=True, index=True)
    stock: int = Field(ge=0)
    anio: int


class Libro(LibroBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    autores: list[Autor] = Relationship(
        back_populates="libros",
        link_model=LibroAutor,
    )
    prestamos: list["Prestamo"] = Relationship(back_populates="libro")


class LibroCreate(LibroBase):
    pass


class LibroUpdate(SQLModel):
    titulo: Optional[str] = None
    isbn: Optional[str] = None
    stock: Optional[int] = Field(default=None, ge=0)
    anio: Optional[int] = None


class LibroRead(LibroBase):
    id: int
    autores: list[AutorRead] = []