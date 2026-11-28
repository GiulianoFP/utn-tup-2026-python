from datetime import date, timedelta
from fastapi.testclient import TestClient
from sqlmodel import Session

from models import Prestamo


def test_crud_autores_y_asociacion_libro(client: TestClient):
    autor_resp = client.post(
        "/autores", json={"nombre": "Jorge Luis Borges", "nacionalidad": "Argentina"}
    )
    assert autor_resp.status_code == 201
    autor_id = autor_resp.json()["id"]

    libro_resp = client.post(
        "/libros",
        json={
            "titulo": "Ficciones",
            "isbn": "978-0-14-028680-9",
            "stock": 3,
            "anio": 1944,
        },
    )
    assert libro_resp.status_code == 201
    libro_id = libro_resp.json()["id"]

    asoc_resp = client.post(f"/libros/{libro_id}/autores/{autor_id}")
    assert asoc_resp.status_code == 200
    assert len(asoc_resp.json()["autores"]) == 1
    assert asoc_resp.json()["autores"][0]["nombre"] == "Jorge Luis Borges"


def test_isbn_y_email_duplicados_retornan_409(client: TestClient):
    libro_payload = {
        "titulo": "Rayuela",
        "isbn": "978-84-204-3132-8",
        "stock": 2,
        "anio": 1963,
    }
    assert client.post("/libros", json=libro_payload).status_code == 201
    assert client.post("/libros", json=libro_payload).status_code == 409

    socio_payload = {"nombre": "Ana", "email": "ana@mail.com", "activo": True}
    assert client.post("/socios", json=socio_payload).status_code == 201
    assert client.post("/socios", json=socio_payload).status_code == 409


def test_recurso_inexistente_retorna_404(client: TestClient):
    assert client.get("/autores/999").status_code == 404
    assert client.get("/libros/999").status_code == 404
    assert client.get("/socios/999").status_code == 404
    assert client.post("/prestamos/999/devolucion").status_code == 404


def test_socio_inactivo_no_puede_pedir_prestamo_403(client: TestClient):
    socio = client.post(
        "/socios", json={"nombre": "Luis", "email": "luis@mail.com", "activo": False}
    ).json()
    libro = client.post(
        "/libros",
        json={"titulo": "El Aleph", "isbn": "ISBN-001", "stock": 2, "anio": 1949},
    ).json()

    resp = client.post(
        "/prestamos", json={"socio_id": socio["id"], "libro_id": libro["id"]}
    )
    assert resp.status_code == 403


def test_prestamo_sin_stock_retorna_409(client: TestClient):
    socio = client.post(
        "/socios", json={"nombre": "Sofía", "email": "sofia@mail.com", "activo": True}
    ).json()
    libro = client.post(
        "/libros",
        json={"titulo": "Bestiario", "isbn": "ISBN-002", "stock": 0, "anio": 1951},
    ).json()

    resp = client.post(
        "/prestamos", json={"socio_id": socio["id"], "libro_id": libro["id"]}
    )
    assert resp.status_code == 409


def test_limite_tres_prestamos_activos_retorna_409(client: TestClient):
    socio = client.post(
        "/socios", json={"nombre": "Martín", "email": "martin@mail.com", "activo": True}
    ).json()

    for idx in range(4):
        libro = client.post(
            "/libros",
            json={
                "titulo": f"Libro {idx}",
                "isbn": f"ISBN-LIM-{idx}",
                "stock": 1,
                "anio": 2000 + idx,
            },
        ).json()
        resp = client.post(
            "/prestamos", json={"socio_id": socio["id"], "libro_id": libro["id"]}
        )
        if idx < 3:
            assert resp.status_code == 201
        else:
            assert resp.status_code == 409

    activos = client.get(f"/socios/{socio['id']}/prestamos?activos=true")
    assert activos.status_code == 200
    assert len(activos.json()) == 3


def test_prestamo_plazo_14_dias_y_devolucion_con_multa(
    client: TestClient, session: Session
):
    socio = client.post(
        "/socios", json={"nombre": "Clara", "email": "clara@mail.com", "activo": True}
    ).json()
    libro = client.post(
        "/libros",
        json={"titulo": "Azul", "isbn": "ISBN-AZUL", "stock": 2, "anio": 1888},
    ).json()

    prestamo_resp = client.post(
        "/prestamos", json={"socio_id": socio["id"], "libro_id": libro["id"]}
    )
    assert prestamo_resp.status_code == 201
    prestamo_data = prestamo_resp.json()

    f_prestamo = date.fromisoformat(prestamo_data["fecha_prestamo"])
    f_venc = date.fromisoformat(prestamo_data["fecha_vencimiento"])
    assert (f_venc - f_prestamo).days == 14

    prestamo_db = session.get(Prestamo, prestamo_data["id"])
    assert prestamo_db is not None
    prestamo_db.fecha_vencimiento = date.today() - timedelta(days=3)
    session.add(prestamo_db)
    session.commit()

    dev_resp = client.post(f"/prestamos/{prestamo_data['id']}/devolucion")
    assert dev_resp.status_code == 200
    assert dev_resp.json()["multa"] == 300.0

    libro_actualizado = client.get(f"/libros/{libro['id']}").json()
    assert libro_actualizado["stock"] == 2

    redev_resp = client.post(f"/prestamos/{prestamo_data['id']}/devolucion")
    assert redev_resp.status_code == 409


def test_filtro_libros_disponibles(client: TestClient):
    client.post(
        "/libros",
        json={"titulo": "Disp", "isbn": "ISBN-D1", "stock": 1, "anio": 2020},
    )
    client.post(
        "/libros",
        json={"titulo": "Agotado", "isbn": "ISBN-D2", "stock": 0, "anio": 2021},
    )

    resp = client.get("/libros?disponibles=true")
    assert resp.status_code == 200
    titulos = [item["titulo"] for item in resp.json()]
    assert "Disp" in titulos
    assert "Agotado" not in titulos