import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.infra.legado import LegadoSimulado
from app.main import create_app

VALIDO = {
    "institucion": "Hospital Regional Norte",
    "servicio": "historia_clinica",
    "descripcion": "El sistema de historia clínica no responde desde las 8:00",
    "impacto": "alto",
    "personas_afectadas": 250,
}


@pytest.fixture
def legado():
    return LegadoSimulado()


@pytest.fixture
def client(legado):
    s = Settings(database_url="sqlite://", api_key=None, app_env="test")
    return TestClient(create_app(s, legado))
