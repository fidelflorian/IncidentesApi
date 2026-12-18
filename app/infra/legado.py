"""Adaptador al sistema heredado (anti-corruption layer).

El heredado usa registro plano en mayúsculas, fecha DDMMAAAA HHMM y prioridad P1..P4.
El dominio nunca ve ese formato: solo este módulo lo conoce.
"""
from __future__ import annotations

from app.domain.models import Incidente, Prioridad
from app.domain.ports import LegadoError

_PRIO = {Prioridad.CRITICA: "P1", Prioridad.ALTA: "P2", Prioridad.MEDIA: "P3", Prioridad.BAJA: "P4"}


def a_registro_legado(inc: Incidente) -> dict:
    return {
        "COD_INC": f"INC{inc.id:08d}",
        "ORG": inc.institucion.upper()[:60],
        "SVC": inc.servicio.value.upper(),
        "PRIO": _PRIO[inc.prioridad],
        "AFECT": str(inc.personas_afectadas).zfill(6),
        "FEC": inc.registrado_en.strftime("%d%m%Y %H%M"),
    }


class LegadoSimulado:
    """Servicio simulado en memoria. `falla=True` emula caída del heredado."""

    def __init__(self, falla: bool = False) -> None:
        self.falla = falla
        self.recibidos: list[dict] = []

    def enviar(self, inc: Incidente) -> str:
        if self.falla:
            raise LegadoError("sistema heredado no disponible")
        reg = a_registro_legado(inc)
        self.recibidos.append(reg)
        return reg["COD_INC"]
