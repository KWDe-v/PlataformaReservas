"""Schemas de webhooks."""
from __future__ import annotations

from datetime import datetime

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field


class WebhookCreate(BaseModel):
    """Registro de uma assinatura de webhook."""

    url: AnyHttpUrl
    event: str = Field(min_length=1, max_length=64)


class WebhookRead(BaseModel):
    """Assinatura de webhook persistida."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    url: str
    event: str
    created_at: datetime
