"""Application factory and ASGI entrypoint for Plataforma de Reservas."""
from __future__ import annotations

from fastapi import FastAPI

from booking import __version__
from booking.config import get_settings
from booking.logging import configure_logging, get_logger


def create_app() -> FastAPI:
    """Build and configure the FastAPI application."""
    settings = get_settings()
    configure_logging(settings.log_level, settings.log_json)
    log = get_logger(__name__)

    app = FastAPI(title=settings.app_name, version=__version__)

    @app.get("/health", tags=["system"])
    async def health() -> dict[str, str]:
        """Liveness probe."""
        return {"status": "ok"}

    @app.get("/version", tags=["system"])
    async def version() -> dict[str, str]:
        """Expose the running service version."""
        return {"name": settings.app_name, "version": __version__}

    log.info("app.startup", app=settings.app_name, version=__version__,
             environment=settings.environment)
    return app


app = create_app()
