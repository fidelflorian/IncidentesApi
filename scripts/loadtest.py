"""Prueba de carga de GET /incidentes?limite=50. Uso: python scripts/loadtest.py
Levanta uvicorn local con BD SQLite sembrada y mide con N hilos concurrentes."""
import json
import os
import statistics as st
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
PORT, TOTAL, NIVELES = 8765, 1000, (10, 50)
UMBRAL_P95_MS = 200.0


def medir(concurrencia: int) -> dict:
    lat, err = [], 0
    lock = threading.Lock()
    local = threading.local()

    def una(_):
        nonlocal err
        if not hasattr(local, "c"):
            local.c = httpx.Client(base_url=f"http://127.0.0.1:{PORT}", timeout=10)
        t = time.perf_counter()
        try:
            ok = local.c.get("/incidentes", params={"limite": 50}).status_code == 200
        except Exception:
            ok = False
        d = (time.perf_counter() - t) * 1000
        with lock:
            lat.append(d)
            err += 0 if ok else 1

    t0 = time.perf_counter()
    with ThreadPoolExecutor(concurrencia) as ex:
        list(ex.map(una, range(TOTAL)))
    dur = time.perf_counter() - t0
    lat.sort()
    return {"concurrencia": concurrencia, "solicitudes": len(lat), "errores": err,
            "tasa_error_pct": round(100 * err / len(lat), 2),
            "latencia_media_ms": round(st.mean(lat), 1),
            "p95_ms": round(lat[int(0.95 * len(lat)) - 1], 1),
            "rps": round(len(lat) / dur, 1)}


def main():
    from scripts.seed import seed
    tmp = Path(tempfile.mkdtemp()) / "carga.db"
    url = f"sqlite:///{tmp.as_posix()}"
    seed(2000, url)
    env = {**os.environ, "DATABASE_URL": url, "LOG_LEVEL": "WARNING", "APP_ENV": "load"}
    srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app_factory", "--factory",
                            "--port", str(PORT), "--log-level", "warning"], cwd=ROOT, env=env)
    try:
        for _ in range(50):
            try:
                httpx.get(f"http://127.0.0.1:{PORT}/salud", timeout=1)
                break
            except Exception:
                time.sleep(0.2)
        medir(5)  # calentamiento
        res = [medir(n) for n in NIVELES]
    finally:
        srv.terminate()
    for r in res:
        r["cumple_hipotesis"] = r["p95_ms"] < UMBRAL_P95_MS and r["errores"] == 0
    print(json.dumps(res, indent=2))
    (ROOT / "docs" / "carga_resultado.json").write_text(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
