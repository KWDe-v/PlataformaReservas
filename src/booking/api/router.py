"""Agregação dos routers de domínio."""
from __future__ import annotations

from fastapi import APIRouter

from booking.api import auth, reservations, resources, webhooks

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(resources.router)
api_router.include_router(reservations.router)
api_router.include_router(webhooks.router)
