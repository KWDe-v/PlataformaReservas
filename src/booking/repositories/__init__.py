"""Repositórios: acesso a dados isolado do restante da aplicação."""
from booking.repositories.reservation_repository import ReservationRepository
from booking.repositories.resource_repository import ResourceRepository
from booking.repositories.user_repository import UserRepository
from booking.repositories.webhook_repository import WebhookRepository

__all__ = [
    "ReservationRepository",
    "ResourceRepository",
    "UserRepository",
    "WebhookRepository",
]
