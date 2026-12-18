"""Repositorio SQLAlchemy que implementa el puerto IncidenteRepositorio."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.domain.models import Estado, Impacto, Incidente, Prioridad, Servicio
from app.domain.ports import DuplicadoError

from .db import IncidenteORM


def _a_dominio(r: IncidenteORM) -> Incidente:
    return Incidente(
        id=r.id, institucion=r.institucion, servicio=Servicio(r.servicio),
        descripcion=r.descripcion, impacto=Impacto(r.impacto),
        personas_afectadas=r.personas_afectadas, estado=Estado(r.estado),
        prioridad=Prioridad(r.prioridad), registrado_en=r.registrado_en, huella=r.huella,
    )


class SqlIncidenteRepositorio:
    def __init__(self, session: Session) -> None:
        self.s = session

    def agregar(self, inc: Incidente) -> Incidente:
        fila = IncidenteORM(
            institucion=inc.institucion, servicio=inc.servicio.value,
            descripcion=inc.descripcion, impacto=inc.impacto.value,
            personas_afectadas=inc.personas_afectadas, estado=inc.estado.value,
            prioridad=inc.prioridad.value, registrado_en=inc.registrado_en,
            huella=inc.huella,
        )
        self.s.add(fila)
        try:
            self.s.commit()
        except IntegrityError as exc:
            self.s.rollback()
            raise DuplicadoError("incidente duplicado") from exc
        return _a_dominio(fila)

    def obtener(self, id_: int) -> Incidente | None:
        fila = self.s.get(IncidenteORM, id_)
        return _a_dominio(fila) if fila else None

    def listar(self, *, estado, limite, desplazamiento):
        q = select(IncidenteORM).order_by(IncidenteORM.id.desc())
        if estado is not None:
            q = q.where(IncidenteORM.estado == estado.value)
        q = q.limit(limite).offset(desplazamiento)
        return [_a_dominio(r) for r in self.s.scalars(q)]

    def guardar(self, inc: Incidente) -> Incidente:
        fila = self.s.get(IncidenteORM, inc.id)
        fila.estado, fila.impacto = inc.estado.value, inc.impacto.value
        fila.personas_afectadas, fila.prioridad = inc.personas_afectadas, inc.prioridad.value
        self.s.commit()
        return _a_dominio(fila)
