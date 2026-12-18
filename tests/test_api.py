"""Pruebas funcionales de API: recorridos completos y errores (RF-01..RF-05)."""
from tests.conftest import VALIDO


def test_recorrido_crear_consultar_actualizar_listar(client):
    r = client.post("/incidentes", json=VALIDO)
    assert r.status_code == 201
    inc = r.json()
    assert inc["prioridad"] == "critica" and inc["estado"] == "registrado"

    assert client.get(f"/incidentes/{inc['id']}").json()["institucion"] == VALIDO["institucion"]

    r = client.patch(f"/incidentes/{inc['id']}", json={"estado": "en_atencion"})
    assert r.status_code == 200 and r.json()["estado"] == "en_atencion"

    lista = client.get("/incidentes", params={"estado": "en_atencion"}).json()
    assert [i["id"] for i in lista] == [inc["id"]]


def test_errores_diferenciados(client):
    assert client.post("/incidentes", json={**VALIDO, "personas_afectadas": -3}).status_code == 422
    assert client.post("/incidentes", json={**VALIDO, "servicio": "x"}).status_code == 422
    assert client.get("/incidentes/999").status_code == 404
    inc = client.post("/incidentes", json=VALIDO).json()
    r = client.patch(f"/incidentes/{inc['id']}", json={"estado": "resuelto"})
    assert r.status_code == 422  # transición REGISTRADO -> RESUELTO no permitida


def test_duplicado_devuelve_409(client):
    assert client.post("/incidentes", json=VALIDO).status_code == 201
    r = client.post("/incidentes", json={**VALIDO, "institucion": "  hospital regional norte "})
    assert r.status_code == 409


def test_legado_simulado_recibe_formato_propio(client, legado):
    inc = client.post("/incidentes", json=VALIDO).json()
    r = client.post(f"/incidentes/{inc['id']}/sincronizar-legado")
    assert r.status_code == 200 and r.json()["referencia_legado"] == f"INC{inc['id']:08d}"
    reg = legado.recibidos[0]
    assert reg["PRIO"] == "P1" and reg["AFECT"] == "000250" and reg["SVC"] == "HISTORIA_CLINICA"


def test_falla_del_legado_devuelve_502_sin_perder_incidente(client, legado):
    inc = client.post("/incidentes", json=VALIDO).json()
    legado.falla = True
    assert client.post(f"/incidentes/{inc['id']}/sincronizar-legado").status_code == 502
    assert client.get(f"/incidentes/{inc['id']}").status_code == 200


def test_api_key_exigida_cuando_se_configura():
    from fastapi.testclient import TestClient
    from app.config import Settings
    from app.main import create_app
    c = TestClient(create_app(Settings(database_url="sqlite://", api_key="secreto")))
    assert c.get("/incidentes").status_code == 401
    assert c.get("/incidentes", headers={"X-API-Key": "secreto"}).status_code == 200
