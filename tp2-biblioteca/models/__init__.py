from models.autor import Autor, AutorCreate, AutorRead, AutorUpdate
from models.libro import Libro, LibroCreate, LibroRead, LibroUpdate
from models.libro_autor import LibroAutor
from models.prestamo import Prestamo, PrestamoCreate, PrestamoRead
from models.socio import Socio, SocioCreate, SocioRead, SocioUpdate

LibroRead.model_rebuild()
PrestamoRead.model_rebuild()

__all__ = [
    "Autor",
    "AutorCreate",
    "AutorRead",
    "AutorUpdate",
    "Libro",
    "LibroAutor",
    "LibroCreate",
    "LibroRead",
    "LibroUpdate",
    "Socio",
    "SocioCreate",
    "SocioRead",
    "SocioUpdate",
    "Prestamo",
    "PrestamoCreate",
    "PrestamoRead",
]