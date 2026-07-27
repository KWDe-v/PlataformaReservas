"""Typed application settings loaded from the environment / .env."""
from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for Plataforma de Reservas."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Plataforma de Reservas"
    environment: str = "development"
    log_level: str = "INFO"
    log_json: bool = False

    # Persistência (SQLAlchemy async). SQLite é usado nos testes.
    database_url: str = "postgresql+asyncpg://booking:booking@localhost:5432/booking"

    # Autenticação JWT.
    jwt_secret: str = "change-me-please-32-bytes-minimum"
    jwt_algorithm: str = "HS256"
    access_token_ttl_seconds: int = 900

    # Política de cancelamento: antecedência mínima (em minutos) para cancelar
    # uma reserva sem penalidade.
    cancellation_window_minutes: int = 60

    # Entrega de webhooks. Em testes/ambientes sem rede permanece desativada e o
    # evento é apenas serializado e registrado no log.
    webhook_delivery_enabled: bool = False


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()
