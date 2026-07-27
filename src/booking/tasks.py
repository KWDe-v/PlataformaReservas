"""Celery tasks for Plataforma de Reservas."""
from __future__ import annotations

from booking.worker import celery_app


@celery_app.task(name="booking.ping")
def ping() -> str:
    """Trivial task used for health checks."""
    return "pong"
