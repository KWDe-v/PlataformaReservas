"""Repositório de assinaturas de webhook."""
from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from booking.models.webhook import WebhookSubscription


class WebhookRepository:
    """Operações de persistência para :class:`WebhookSubscription`."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, subscription: WebhookSubscription) -> WebhookSubscription:
        """Persist a new webhook subscription."""
        self._session.add(subscription)
        await self._session.flush()
        return subscription

    async def list_for_event(self, event: str) -> Sequence[WebhookSubscription]:
        """Return every subscription registered for ``event``."""
        result = await self._session.execute(
            select(WebhookSubscription)
            .where(WebhookSubscription.event == event)
            .order_by(WebhookSubscription.id)
        )
        return result.scalars().all()
