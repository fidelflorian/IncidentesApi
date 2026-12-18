"""Regla explícita y verificable de asignación de prioridad (RF-03)."""
from __future__ import annotations

from .models import Impacto, Prioridad, Servicio

SERVICIOS_ESENCIALES = frozenset(
    {Servicio.HISTORIA_CLINICA, Servicio.TELEMEDICINA, Servicio.CONECTIVIDAD}
)
UMBRAL_PERSONAS_ALTO = 100
UMBRAL_PERSONAS_MEDIO = 50


def asignar_prioridad(servicio: Servicio, impacto: Impacto, personas: int) -> Prioridad:
    """
    CRITICA: servicio esencial + impacto alto + >= 100 personas.
    ALTA:    impacto alto y (servicio esencial o >= 100 personas),
             o servicio esencial con impacto medio y >= 100 personas.
    MEDIA:   impacto medio, o >= 50 personas.
    BAJA:    resto.
    """
    if personas < 0:
        raise ValueError("personas debe ser >= 0")
    esencial = servicio in SERVICIOS_ESENCIALES
    masivo = personas >= UMBRAL_PERSONAS_ALTO

    if esencial and impacto is Impacto.ALTO and masivo:
        return Prioridad.CRITICA
    if impacto is Impacto.ALTO and (esencial or masivo):
        return Prioridad.ALTA
    if esencial and impacto is Impacto.MEDIO and masivo:
        return Prioridad.ALTA
    if impacto is Impacto.MEDIO or personas >= UMBRAL_PERSONAS_MEDIO:
        return Prioridad.MEDIA
    return Prioridad.BAJA
