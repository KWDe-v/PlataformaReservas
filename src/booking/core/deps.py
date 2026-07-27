"""Dependências da FastAPI: sessão, serviços e usuário autenticado."""
from __future__ import annotations

from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from booking.core.exceptions import AuthenticationError
from booking.core.security import decode_access_token
from booking.db.session import get_session
from booking.models.user import User
from booking.repositories.reservation_repository import ReservationRepository
from booking.repositories.resource_repository import ResourceRepository
from booking.repositories.user_repository import UserRepository
from booking.repositories.webhook_repository import WebhookRepository
from booking.services.auth_service import AuthService
from booking.services.reservation_service import ReservationService
from booking.services.resource_service import ResourceService
from booking.services.webhook_service import WebhookService

# ``auto_error=False`` para que a ausência de token gere nossa AuthenticationError
# (401 padronizado) em vez da resposta genérica da FastAPI.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/token", auto_error=False)

SessionDep = Annotated[AsyncSession, Depends(get_session)]


def get_auth_service(session: SessionDep) -> AuthService:
    """Build the authentication service for the request session."""
    return AuthService(UserRepository(session))


def get_resource_service(session: SessionDep) -> ResourceService:
    """Build the resource service for the request session."""
    return ResourceService(ResourceRepository(session), ReservationRepository(session))


def get_webhook_service(session: SessionDep) -> WebhookService:
    """Build the webhook service for the request session."""
    return WebhookService(WebhookRepository(session))


def get_reservation_service(session: SessionDep) -> ReservationService:
    """Build the reservation service for the request session."""
    return ReservationService(
        ReservationRepository(session),
        ResourceRepository(session),
        WebhookService(WebhookRepository(session)),
    )


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
ResourceServiceDep = Annotated[ResourceService, Depends(get_resource_service)]
WebhookServiceDep = Annotated[WebhookService, Depends(get_webhook_service)]
ReservationServiceDep = Annotated[ReservationService, Depends(get_reservation_service)]


async def get_current_user(
    session: SessionDep,
    token: Annotated[str | None, Depends(oauth2_scheme)],
) -> User:
    """Resolve the authenticated user from the bearer token."""
    if not token:
        raise AuthenticationError("credenciais ausentes")
    subject = decode_access_token(token)
    try:
        user_id = int(subject)
    except ValueError as exc:
        raise AuthenticationError("identificador de usuário inválido") from exc
    user = await UserRepository(session).get_by_id(user_id)
    if user is None or not user.is_active:
        raise AuthenticationError("usuário não encontrado ou inativo")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
