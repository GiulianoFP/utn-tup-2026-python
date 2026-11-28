from datetime import date
from typing import TYPE_CHECKING, Optional
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from models.libro import Libro
    from models.socio import Socio


class PrestamoBase(SQLModel):
    socio_id: int = Field(foreign_key="socio.id")
    libro_id: int = Field(foreign_key="libro.id")
    fecha_prestamo: date
    fecha_vencimiento: date
    fecha_devolucion: Optional[date] = None
    multa: float = 0.0


class Prestamo(PrestamoBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    socio: Optional["Socio"] = Relationship(back_populates="prestamos")
    libro: Optional["Libro"] = Relationship(back_populates="prestamos")


class PrestamoCreate(SQLModel):
    socio_id: int
    libro_id: int


class PrestamoRead(PrestamoBase):
    id: int