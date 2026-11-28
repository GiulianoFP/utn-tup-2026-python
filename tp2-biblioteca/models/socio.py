from typing import TYPE_CHECKING, Optional
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from models.prestamo import Prestamo


class SocioBase(SQLModel):
    nombre: str
    email: str = Field(unique=True, index=True)
    activo: bool = True


class Socio(SocioBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    prestamos: list["Prestamo"] = Relationship(back_populates="socio")


class SocioCreate(SocioBase):
    pass


class SocioUpdate(SQLModel):
    nombre: Optional[str] = None
    email: Optional[str] = None
    activo: Optional[bool] = None


class SocioRead(SocioBase):
    id: int