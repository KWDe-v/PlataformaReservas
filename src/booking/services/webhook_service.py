"""Serviço de webhooks: registro e disparo de eventos."""
from __future__ import annotations

from typing import Any

from booking.logging import get_logger
from booking.models.webhook import WebhookSubscription
from booking.repositories.webhook_repository import WebhookRepository
from booking.tasks import deliver_webhook

log = get_logger(__name__)


class WebhookService:
    """Casos de uso de webhooks."""

    def __init__(self, subscriptions: WebhookRepository) -> None:
        self._subscriptions = subscriptions

    async def register(self, url: str, event: str) -> WebhookSubscription:
        """Register a URL to receive notifications for an event type."""
        subscription = WebhookSubscription(url=url, event=event)
        await self._subscriptions.add(subscription)
        log.info("webhook.registered", subscription_id=subscription.id, event_name=event)
        return subscription

    async def dispatch(self, event: str, data: dict[str, Any]) -> int:
        """Fan out an event to every subscription, returning the count.

        Cada entrega é enfileirada na task Celery ``deliver_webhook``. Em testes
        (modo *eager*) a task roda inline e apenas serializa o payload, sem HTTP.
        """
        subscriptions = await self._subscriptions.list_for_event(event)
        for subscription in subscriptions:
            deliver_webhook.delay(subscription.url, event, data)
        log.info("webhook.dispatched", event_name=event, count=len(subscriptions))
        return len(subscriptions)
