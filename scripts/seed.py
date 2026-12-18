"""Genera datos de prueba: python scripts/seed.py [N] (usa DATABASE_URL)."""
import random
import sys

from app.config import get_settings
from app.domain.models import Impacto, Servicio
from app.domain.services import IncidenteService
from app.infra.db import make_engine, make_session_factory
from app.infra.legado import LegadoSimulado
from app.infra.repository import SqlIncidenteRepositorio


def seed(n: int = 2000, url: str | None = None) -> int:
    random.seed(42)
    f = make_session_factory(make_engine(url or get_settings().database_url))
    with f() as s:
        svc = IncidenteService(SqlIncidenteRepositorio(s), LegadoSimulado())
        for i in range(n):
            svc.crear(f"Institución {i % 80}", random.choice(list(Servicio)),
                      f"Falla reportada número {i} en el servicio", random.choice(list(Impacto)),
                      random.randint(0, 600))
    return n


if __name__ == "__main__":
    print(seed(int(sys.argv[1]) if len(sys.argv) > 1 else 2000), "incidentes creados")
