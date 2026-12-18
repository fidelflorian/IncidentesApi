"""cProfile de la operación listar (capa servicio+repositorio, sin HTTP)."""
import cProfile
import pstats
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.domain.services import IncidenteService  # noqa: E402
from app.infra.db import make_engine, make_session_factory  # noqa: E402
from app.infra.legado import LegadoSimulado  # noqa: E402
from app.infra.repository import SqlIncidenteRepositorio  # noqa: E402
from scripts.seed import seed  # noqa: E402

url = f"sqlite:///{(Path(tempfile.mkdtemp()) / 'p.db').as_posix()}"
seed(2000, url)
f = make_session_factory(make_engine(url))
with f() as s:
    svc = IncidenteService(SqlIncidenteRepositorio(s), LegadoSimulado())
    pr = cProfile.Profile()
    pr.enable()
    for _ in range(300):
        svc.listar(limite=50)
    pr.disable()
out = ROOT / "docs" / "cprofile_resultado.txt"
with out.open("w") as fh:
    pstats.Stats(pr, stream=fh).sort_stats("cumulative").print_stats(14)
print(out.read_text())
