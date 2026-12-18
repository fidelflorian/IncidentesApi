"""Integración servicio + repositorio SQLAlchemy sobre SQLite (RF-01, RF-04, R-02)."""
import pytest

from app.domain.models import Estado, Impacto, Servicio
from app.domain.ports import DuplicadoError
from app.domain.services import IncidenteService
from app.infra.db import make_engine, make_session_factory
from app.infra.legado import LegadoSimulado
from app.infra.repository import SqlIncidenteRepositorio


@pytest.fixture
def svc(tmp_path):
    f = make_session_factory(make_engine(f"sqlite:///{tmp_path/'t.db'}"))
    s = f()
    yield IncidenteService(SqlIncidenteRepositorio(s), LegadoSimulado())
    s.close()


def _crear(svc, desc="Caída total del servicio de telemedicina"):
    return svc.crear("Centro de Salud Sur", Servicio.TELEMEDICINA, desc, Impacto.ALTO, 300)


def test_persiste_y_recupera_con_prioridad(svc):
    inc = _crear(svc)
    leido = svc.obtener(inc.id)
    assert leido.prioridad.value == "critica" and leido.estado is Estado.REGISTRADO


def test_actualizar_recalcula_prioridad_y_persiste(svc):
    inc = _crear(svc)
    svc.actualizar(inc.id, impacto=Impacto.BAJO, personas=5, estado=Estado.EN_ATENCION)
    leido = svc.obtener(inc.id)
    assert leido.prioridad.value == "baja"
    assert leido.estado is Estado.EN_ATENCION and leido.personas_afectadas == 5


def test_restriccion_unica_rechaza_duplicado(svc):
    _crear(svc)
    with pytest.raises(DuplicadoError):
        _crear(svc)
    assert len(svc.listar()) == 1  # la transacción fallida no dejó residuos
