"""Interfaz HTTP. Traduce excepciones del dominio a códigos HTTP diferenciados."""
from __future__ import annotations

import logging
import secrets
from typing import Iterator

from fastapi import APIRouter, Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session, sessionmaker

from app.config import Settings, get_settings
from app.domain.models import Estado
from app.domain.ports import (
    DuplicadoError,
    LegadoError,
    LegadoGateway,
    NoEncontradoError,
    TransicionInvalidaError,
)
from app.domain.services import IncidenteService
from app.infra.db import make_engine, make_session_factory
from app.infra.legado import LegadoSimulado
from app.infra.repository import SqlIncidenteRepositorio
from app.schemas import IncidenteIn, IncidenteOut, IncidentePatch, SyncOut


def create_app(settings: Settings | None = None, legado: LegadoGateway | None = None) -> FastAPI:
    settings = settings or get_settings()
    logging.basicConfig(level=settings.log_level,
                        format="%(asctime)s %(levelname)s %(name)s %(message)s")
    engine = make_engine(settings.database_url)
    factory: sessionmaker = make_session_factory(engine)
    legado = legado or LegadoSimulado()

    def get_session() -> Iterator[Session]:
        with factory() as s:
            yield s

    def get_service(s: Session = Depends(get_session)) -> IncidenteService:
        return IncidenteService(SqlIncidenteRepositorio(s), legado)

    def auth(x_api_key: str | None = Header(default=None)) -> None:
        if settings.api_key and not (
            x_api_key and secrets.compare_digest(x_api_key, settings.api_key)
        ):
            raise HTTPException(401, "credencial inválida")

    router = APIRouter(prefix="/incidentes", dependencies=[Depends(auth)])

    @router.post("", response_model=IncidenteOut, status_code=201)
    def crear(body: IncidenteIn, svc: IncidenteService = Depends(get_service)):
        return svc.crear(body.institucion, body.servicio, body.descripcion,
                         body.impacto, body.personas_afectadas)

    @router.get("", response_model=list[IncidenteOut])
    def listar(estado: Estado | None = None, limite: int = Query(50, ge=1, le=200),
               desplazamiento: int = Query(0, ge=0),
               svc: IncidenteService = Depends(get_service)):
        return svc.listar(estado, limite, desplazamiento)

    @router.get("/{id_}", response_model=IncidenteOut)
    def obtener(id_: int, svc: IncidenteService = Depends(get_service)):
        return svc.obtener(id_)

    @router.patch("/{id_}", response_model=IncidenteOut)
    def actualizar(id_: int, body: IncidentePatch, svc: IncidenteService = Depends(get_service)):
        return svc.actualizar(id_, estado=body.estado, impacto=body.impacto,
                              personas=body.personas_afectadas)

    @router.post("/{id_}/sincronizar-legado", response_model=SyncOut)
    def sincronizar(id_: int, svc: IncidenteService = Depends(get_service)):
        return SyncOut(referencia_legado=svc.sincronizar_legado(id_))

    app = FastAPI(title="API de Incidentes de Soporte", version="1.0.0")
    app.include_router(router)

    @app.get("/salud")
    def salud():
        return {"estado": "ok"}

    def _err(status: int, msg: str):
        return JSONResponse(status_code=status, content={"detalle": msg})

    @app.exception_handler(DuplicadoError)
    async def _dup(_: Request, __: DuplicadoError):
        return _err(409, "ya existe un incidente equivalente")

    @app.exception_handler(NoEncontradoError)
    async def _nf(_: Request, __: NoEncontradoError):
        return _err(404, "incidente no encontrado")

    @app.exception_handler(TransicionInvalidaError)
    async def _tr(_: Request, e: TransicionInvalidaError):
        return _err(422, f"transición de estado inválida: {e}")

    @app.exception_handler(LegadoError)
    async def _lg(_: Request, __: LegadoError):
        return _err(502, "sistema heredado no disponible")

    return app


def app_factory() -> FastAPI:  # uvicorn app.main:app_factory --factory
    return create_app()
