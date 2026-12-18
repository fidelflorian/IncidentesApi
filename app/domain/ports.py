"""Puertos (interfaces) que el dominio exige; la infraestructura los implementa."""
from __future__ import annotations

from typing import Protocol

from .models import Estado, Incidente


class DuplicadoError(Exception):
    pass


class NoEncontradoError(Exception):
    pass


class TransicionInvalidaError(Exception):
    pass


class LegadoError(Exception):
    """Fallo al intercambiar datos con el sistema heredado."""


class IncidenteRepositorio(Protocol):
    def agregar(self, inc: Incidente) -> Incidente: ...
    def obtener(self, id_: int) -> Incidente | None: ...
    def listar(self, *, estado: Estado | None, limite: int, desplazamiento: int) -> list[Incidente]: ...
    def guardar(self, inc: Incidente) -> Incidente: ...


class LegadoGateway(Protocol):
    def enviar(self, inc: Incidente) -> str:
        """Envía el incidente al heredado y devuelve su referencia externa."""


class Resumidor(Protocol):
    """Punto de extensión para un servicio generativo de IA (no implementado)."""

    def resumir(self, texto: str) -> str: ...
