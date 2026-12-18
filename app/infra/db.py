"""Motor, sesión y mapeo ORM (SQLAlchemy 2.x)."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Index, Integer, String, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from sqlalchemy.pool import StaticPool


class Base(DeclarativeBase):
    pass


class IncidenteORM(Base):
    __tablename__ = "incidentes"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    institucion: Mapped[str] = mapped_column(String(200))
    servicio: Mapped[str] = mapped_column(String(40))
    descripcion: Mapped[str] = mapped_column(Text)
    impacto: Mapped[str] = mapped_column(String(10))
    personas_afectadas: Mapped[int] = mapped_column(Integer)
    estado: Mapped[str] = mapped_column(String(20), index=True)
    prioridad: Mapped[str] = mapped_column(String(10))
    registrado_en: Mapped[datetime] = mapped_column(DateTime)
    # Restricción única: prevención de duplicados a nivel de BD (RNF consistencia)
    huella: Mapped[str] = mapped_column(String(64), unique=True)

    __table_args__ = (Index("ix_incidentes_registrado_en", "registrado_en"),)


def make_engine(url: str):
    if url.startswith("sqlite"):
        kwargs: dict = {"connect_args": {"check_same_thread": False}}
        if ":memory:" in url or url in ("sqlite://", "sqlite:///"):
            kwargs["poolclass"] = StaticPool
        return create_engine(url, **kwargs)
    return create_engine(url, pool_pre_ping=True)


def make_session_factory(engine) -> sessionmaker:
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, expire_on_commit=False)
