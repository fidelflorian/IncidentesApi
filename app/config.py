"""Configuración externa. Valores desde variables de entorno o config/<APP_ENV>.env."""
from __future__ import annotations

import os
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

_ENV = os.getenv("APP_ENV", "dev")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(f"config/{_ENV}.env", ".env"), extra="ignore"
    )

    app_env: str = _ENV
    database_url: str = "sqlite:///./incidentes.db"
    api_key: str | None = None  # si se define, se exige cabecera X-API-Key
    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    return Settings()
