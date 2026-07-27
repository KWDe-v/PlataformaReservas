"""Celery tasks for Plataforma de Reservas.

As tasks recebem apenas dados serializáveis (nunca objetos ORM ou sessões), de
modo que possam ser executadas por um worker isolado. Em testes rodam de forma
síncrona (``CELERY_TASK_ALWAYS_EAGER=True``).
"""
from __future__ import annotations

import json
from typing import Any

from booking.config import get_settings
from booking.logging import get_logger
from booking.worker import celery_app

log = get_logger(__name__)


@celery_app.task(name="booking.ping")  # type: ignore[untyped-decorator]
def ping() -> str:
    """Trivial task used for health checks."""
    return "pong"


@celery_app.task(name="booking.send_confirmation")  # type: ignore[untyped-decorator]
def send_confirmation(reservation_id: int, email: str, start: int, end: int) -> dict[str, Any]:
    """Notify a user that a reservation was created and is pending confirmation."""
    payload: dict[str, Any] = {
        "type": "reservation.confirmation",
        "reservation_id": reservation_id,
        "email": email,
        "start": start,
        "end": end,
    }
    log.info("reservation.confirmation.sent", **payload)
    return payload


@celery_app.task(name="booking.send_reminder")  # type: ignore[untyped-decorator]
def send_reminder(reservation_id: int, email: str, start: int) -> dict[str, Any]:
    """Send a reminder for an upcoming reservation."""
    payload: dict[str, Any] = {
        "type": "reservation.reminder",
        "reservation_id": reservation_id,
        "email": email,
        "start": start,
    }
    log.info("reservation.reminder.sent", **payload)
    return payload


@celery_app.task(name="booking.deliver_webhook")  # type: ignore[untyped-decorator]
def deliver_webhook(url: str, event: str, data: dict[str, Any]) -> dict[str, Any]:
    """Deliver a webhook event.

    A entrega HTTP real só ocorre quando ``webhook_delivery_enabled`` está ativo.
    Em testes/ambientes sem rede o payload é apenas serializado e registrado,
    conforme exigido.
    """
    body = {"event": event, "data": data}
    serialized = json.dumps(body, default=str, ensure_ascii=False)
    settings = get_settings()
    if settings.webhook_delivery_enabled:
        import httpx

        response = httpx.post(url, content=serialized, headers={"content-type": "application/json"})
        log.info("webhook.delivered", url=url, event_name=event, status=response.status_code)
        return {"url": url, "event": event, "status": response.status_code}
    log.info("webhook.serialized", url=url, event_name=event, body=serialized)
    return {"url": url, "event": event, "body": serialized}
