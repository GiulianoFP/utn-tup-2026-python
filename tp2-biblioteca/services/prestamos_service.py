from datetime import date, timedelta
from fastapi import HTTPException, status
from sqlmodel import Session, select

from models import Prestamo
from services.libros_service import obtener_libro_o_404
from services.socios_service import obtener_socio_o_404

DIAS_PRESTAMO = 14
MAX_PRESTAMOS_ACTIVOS = 3
MULTA_POR_DIA = 100.0


def registrar_prestamo(session: Session, socio_id: int, libro_id: int) -> Prestamo:
    socio = obtener_socio_o_404(session, socio_id)
    libro = obtener_libro_o_404(session, libro_id)

    # Regla 3: Socio inactivo -> 403
    if not socio.activo:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="El socio está inactivo y no puede pedir préstamos",
        )

    # Regla 2: Sin stock -> 409
    if libro.stock <= 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No hay stock disponible para este libro",
        )

    # Regla 1: Máximo 3 préstamos activos -> 409
    prestamos_activos = session.exec(
        select(Prestamo).where(
            Prestamo.socio_id == socio_id,
            Prestamo.fecha_devolucion.is_(None),  # type: ignore[union-attr]
        )
    ).all()
    if len(prestamos_activos) >= MAX_PRESTAMOS_ACTIVOS:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El socio ya alcanzó el máximo de 3 préstamos activos",
        )

    # Regla 4: Plazo de 14 días y descuento de stock
    fecha_hoy = date.today()
    prestamo = Prestamo(
        socio_id=socio_id,
        libro_id=libro_id,
        fecha_prestamo=fecha_hoy,
        fecha_vencimiento=fecha_hoy + timedelta(days=DIAS_PRESTAMO),
        fecha_devolucion=None,
        multa=0.0,
    )
    libro.stock -= 1

    session.add(prestamo)
    session.add(libro)
    session.commit()
    session.refresh(prestamo)
    return prestamo


def registrar_devolucion(session: Session, prestamo_id: int) -> Prestamo:
    prestamo = session.get(Prestamo, prestamo_id)
    if not prestamo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Préstamo no encontrado",
        )

    # Regla 6: Ya devuelto -> 409
    if prestamo.fecha_devolucion is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El préstamo ya fue devuelto anteriormente",
        )

    # Regla 5: Reposición de stock y cálculo de multa
    fecha_dev = date.today()
    prestamo.fecha_devolucion = fecha_dev
    dias_atraso = max(0, (fecha_dev - prestamo.fecha_vencimiento).days)
    prestamo.multa = dias_atraso * MULTA_POR_DIA

    libro = obtener_libro_o_404(session, prestamo.libro_id)
    libro.stock += 1

    session.add(prestamo)
    session.add(libro)
    session.commit()
    session.refresh(prestamo)
    return prestamo