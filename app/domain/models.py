"""Entidades y reglas del dominio. No depende de FastAPI ni de SQLAlchemy."""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class Servicio(str, Enum):
    PLATAFORMA_EDUCATIVA = "plataforma_educativa"
    HISTORIA_CLINICA = "historia_clinica"
    TELEMEDICINA = "telemedicina"
    CONECTIVIDAD = "conectividad"
    CORREO = "correo"
    OTRO = "otro"


class Impacto(str, Enum):
    BAJO = "bajo"
    MEDIO = "medio"
    ALTO = "alto"


class Prioridad(str, Enum):
    BAJA = "baja"
    MEDIA = "media"
    ALTA = "alta"
    CRITICA = "critica"


class Estado(str, Enum):
    REGISTRADO = "registrado"
    EN_ATENCION = "en_atencion"
    RESUELTO = "resuelto"
    CERRADO = "cerrado"


TRANSICIONES: dict[Estado, set[Estado]] = {
    Estado.REGISTRADO: {Estado.EN_ATENCION, Estado.CERRADO},
    Estado.EN_ATENCION: {Estado.RESUELTO, Estado.CERRADO},
    Estado.RESUELTO: {Estado.CERRADO, Estado.EN_ATENCION},
    Estado.CERRADO: set(),
}


@dataclass
class Incidente:
    institucion: str
    servicio: Servicio
    descripcion: str
    impacto: Impacto
    personas_afectadas: int
    estado: Estado
    prioridad: Prioridad
    registrado_en: datetime
    huella: str
    id: int | None = None


def calcular_huella(institucion: str, servicio: Servicio | str, descripcion: str) -> str:
    """Huella estable para detectar duplicados (ignora mayúsculas y espacios)."""
    norm = lambda s: re.sub(r"\s+", " ", str(s).strip().lower())  # noqa: E731
    servicio_v = servicio.value if isinstance(servicio, Servicio) else servicio
    base = "|".join((norm(institucion), norm(servicio_v), norm(descripcion)))
    return hashlib.sha256(base.encode("utf-8")).hexdigest()


def transicion_valida(actual: Estado, nuevo: Estado) -> bool:
    return nuevo in TRANSICIONES[actual]
