"""Esquemas de entrada/salida de la API (validación en el borde)."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.domain.models import Estado, Impacto, Prioridad, Servicio


class IncidenteIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    institucion: str = Field(min_length=3, max_length=200)
    servicio: Servicio
    descripcion: str = Field(min_length=10, max_length=5000)
    impacto: Impacto
    personas_afectadas: int = Field(ge=0, le=10_000_000)

    @field_validator("institucion", "descripcion")
    @classmethod
    def _no_vacio(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("no puede estar vacío")
        return v


class IncidentePatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    estado: Estado | None = None
    impacto: Impacto | None = None
    personas_afectadas: int | None = Field(default=None, ge=0, le=10_000_000)


class IncidenteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    institucion: str
    servicio: Servicio
    descripcion: str
    impacto: Impacto
    personas_afectadas: int
    estado: Estado
    prioridad: Prioridad
    registrado_en: datetime


class SyncOut(BaseModel):
    referencia_legado: str
