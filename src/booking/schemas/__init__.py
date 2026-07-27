"""Schemas Pydantic v2 para entrada e saída da API."""
from booking.schemas.auth import Token, UserCreate, UserRead
from booking.schemas.reservation import (
    ReservationCreate,
    ReservationRead,
)
from booking.schemas.resource import (
    AvailabilityRuleCreate,
    AvailabilityRuleRead,
    ResourceCreate,
    ResourceRead,
    ResourceUpdate,
    SlotRead,
)
from booking.schemas.webhook import WebhookCreate, WebhookRead

__all__ = [
    "AvailabilityRuleCreate",
    "AvailabilityRuleRead",
    "ReservationCreate",
    "ReservationRead",
    "ResourceCreate",
    "ResourceRead",
    "ResourceUpdate",
    "SlotRead",
    "Token",
    "UserCreate",
    "UserRead",
    "WebhookCreate",
    "WebhookRead",
]
