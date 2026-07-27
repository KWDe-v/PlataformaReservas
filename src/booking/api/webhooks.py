"""Endpoints de webhooks."""
from __future__ import annotations

from fastapi import APIRouter, status

from booking.core.deps import CurrentUser, WebhookServiceDep
from booking.schemas.webhook import WebhookCreate, WebhookRead

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.post("", response_model=WebhookRead, status_code=status.HTTP_201_CREATED)
async def register_webhook(
    data: WebhookCreate, service: WebhookServiceDep, _: CurrentUser
) -> WebhookRead:
    """Registrar uma URL para receber eventos (requer autenticação)."""
    subscription = await service.register(str(data.url), data.event)
    return WebhookRead.model_validate(subscription)
