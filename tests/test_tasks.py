"""Testes das tasks Celery em modo eager e do disparo de webhooks."""
from __future__ import annotations

from httpx import AsyncClient

from booking.tasks import deliver_webhook, send_confirmation, send_reminder
from booking.worker import celery_app


def test_celery_is_eager_in_tests() -> None:
    assert celery_app.conf.task_always_eager is True


def test_send_confirmation_eager() -> None:
    result = send_confirmation.delay(42, "user@example.com", 100, 160)
    payload = result.get()
    assert payload["type"] == "reservation.confirmation"
    assert payload["reservation_id"] == 42


def test_send_reminder_eager() -> None:
    payload = send_reminder.delay(7, "user@example.com", 100).get()
    assert payload["type"] == "reservation.reminder"


def test_deliver_webhook_serializes_without_http() -> None:
    # Sem entrega HTTP: a task apenas serializa o payload.
    payload = deliver_webhook.delay(
        "https://example.com/hook", "reservation.created", {"reservation_id": 1}
    ).get()
    assert payload["url"] == "https://example.com/hook"
    assert "\"reservation_id\": 1" in payload["body"]


async def test_register_webhook(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    response = await client.post(
        "/webhooks",
        json={"url": "https://example.com/hook", "event": "reservation.created"},
        headers=auth_headers,
    )
    assert response.status_code == 201
    assert response.json()["event"] == "reservation.created"
