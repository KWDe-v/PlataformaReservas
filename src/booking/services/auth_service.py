"""Serviço de autenticação e registro de usuários."""
from __future__ import annotations

from booking.core.exceptions import AuthenticationError, ConflictError
from booking.core.security import create_access_token, hash_password, verify_password
from booking.logging import get_logger
from booking.models.user import User
from booking.repositories.user_repository import UserRepository

log = get_logger(__name__)


class AuthService:
    """Casos de uso de autenticação."""

    def __init__(self, users: UserRepository) -> None:
        self._users = users

    async def register(self, email: str, password: str) -> User:
        """Register a new user, rejecting duplicate e-mails."""
        normalized = email.strip().lower()
        if await self._users.get_by_email(normalized) is not None:
            raise ConflictError("e-mail já cadastrado")
        user = User(email=normalized, hashed_password=hash_password(password))
        await self._users.add(user)
        log.info("user.registered", user_id=user.id, email=user.email)
        return user

    async def authenticate(self, email: str, password: str) -> User:
        """Return the user matching the credentials or raise."""
        normalized = email.strip().lower()
        user = await self._users.get_by_email(normalized)
        if user is None or not verify_password(password, user.hashed_password):
            raise AuthenticationError("credenciais inválidas")
        if not user.is_active:
            raise AuthenticationError("usuário inativo")
        return user

    async def login(self, email: str, password: str) -> str:
        """Authenticate and return a signed access token."""
        user = await self.authenticate(email, password)
        token = create_access_token(str(user.id))
        log.info("user.login", user_id=user.id)
        return token
