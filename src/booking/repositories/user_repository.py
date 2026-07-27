"""Repositório de usuários."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from booking.models.user import User


class UserRepository:
    """Operações de persistência para :class:`User`."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, user: User) -> User:
        """Persist a new user and flush to obtain its identity."""
        self._session.add(user)
        await self._session.flush()
        return user

    async def get_by_id(self, user_id: int) -> User | None:
        """Return the user with ``user_id`` or ``None``."""
        return await self._session.get(User, user_id)

    async def get_by_email(self, email: str) -> User | None:
        """Return the user with ``email`` or ``None``."""
        result = await self._session.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()
