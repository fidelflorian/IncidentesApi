"""Casos de uso. Orquesta reglas del dominio y puertos."""
from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Callable

from .models import Estado, Impacto, Incidente, Servicio, calcular_huella, transicion_valida
from .ports import (
    IncidenteRepositorio,
    LegadoGateway,
    NoEncontradoError,
    TransicionInvalidaError,
)
from .priority import asignar_prioridad

log = logging.getLogger("incidentes")


class IncidenteService:
    def __init__(
        self,
        repo: IncidenteRepositorio,
        legado: LegadoGateway,
        reloj: Callable[[], datetime] = lambda: datetime.now(timezone.utc),
    ) -> None:
        self.repo, self.legado, self.reloj = repo, legado, reloj

    def crear(self, institucion: str, servicio: Servicio, descripcion: str,
              impacto: Impacto, personas: int) -> Incidente:
        inc = Incidente(
            institucion=institucion.strip(),
            servicio=servicio,
            descripcion=descripcion.strip(),
            impacto=impacto,
            personas_afectadas=personas,
            estado=Estado.REGISTRADO,
            prioridad=asignar_prioridad(servicio, impacto, personas),
            registrado_en=self.reloj(),
            huella=calcular_huella(institucion, servicio, descripcion),
        )
        inc = self.repo.agregar(inc)  # puede lanzar DuplicadoError
        log.info("incidente creado id=%s prioridad=%s", inc.id, inc.prioridad.value)
        return inc

    def obtener(self, id_: int) -> Incidente:
        inc = self.repo.obtener(id_)
        if inc is None:
            raise NoEncontradoError(id_)
        return inc

    def listar(self, estado: Estado | None = None, limite: int = 50, desplazamiento: int = 0):
        return self.repo.listar(estado=estado, limite=limite, desplazamiento=desplazamiento)

    def actualizar(self, id_: int, *, estado: Estado | None = None,
                   impacto: Impacto | None = None, personas: int | None = None) -> Incidente:
        inc = self.obtener(id_)
        if estado is not None and estado != inc.estado:
            if not transicion_valida(inc.estado, estado):
                raise TransicionInvalidaError(f"{inc.estado.value} -> {estado.value}")
            inc.estado = estado
        if impacto is not None:
            inc.impacto = impacto
        if personas is not None:
            inc.personas_afectadas = personas
        inc.prioridad = asignar_prioridad(inc.servicio, inc.impacto, inc.personas_afectadas)
        inc = self.repo.guardar(inc)
        log.info("incidente actualizado id=%s estado=%s prioridad=%s",
                 inc.id, inc.estado.value, inc.prioridad.value)
        return inc

    def sincronizar_legado(self, id_: int) -> str:
        inc = self.obtener(id_)
        ref = self.legado.enviar(inc)  # puede lanzar LegadoError
        log.info("incidente sincronizado id=%s ref=%s", id_, ref)
        return ref
