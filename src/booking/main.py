"""Application factory and ASGI entrypoint for Plataforma de Reservas."""
from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from booking import __version__
from booking import models as models
from booking.api import api_router
from booking.config import get_settings
from booking.core.exceptions import DomainError
from booking.db.base import Base
from booking.db.session import get_engine
from booking.logging import configure_logging, get_logger


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Create the database schema on startup."""
    engine = get_engine()
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    yield


def create_app() -> FastAPI:
    """Build and configure the FastAPI application."""
    settings = get_settings()
    configure_logging(settings.log_level, settings.log_json)
    log = get_logger(__name__)

    app = FastAPI(title=settings.app_name, version=__version__, lifespan=lifespan)

    @app.exception_handler(DomainError)
    async def _domain_error_handler(_: Request, exc: DomainError) -> JSONResponse:
        """Translate domain errors into consistent JSON responses."""
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": {"code": exc.code, "message": exc.message}},
        )

    @app.get("/health", tags=["system"])
    async def health() -> dict[str, str]:
        """Liveness probe."""
        return {"status": "ok"}

    @app.get("/version", tags=["system"])
    async def version() -> dict[str, str]:
        """Expose the running service version."""
        return {"name": settings.app_name, "version": __version__}

    app.include_router(api_router)

    log.info("app.startup", app=settings.app_name, version=__version__,
             environment=settings.environment)
    return app


app = create_app()
