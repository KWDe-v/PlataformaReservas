"""Repositório de recursos e regras de disponibilidade."""
from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from booking.models.availability_rule import AvailabilityRule
from booking.models.resource import Resource


class ResourceRepository:
    """Operações de persistência para :class:`Resource`."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, resource: Resource) -> Resource:
        """Persist a new resource and flush to obtain its identity."""
        self._session.add(resource)
        await self._session.flush()
        return resource

    async def get_by_id(self, resource_id: int) -> Resource | None:
        """Return the resource with ``resource_id`` or ``None``."""
        return await self._session.get(Resource, resource_id)

    async def list_all(self) -> Sequence[Resource]:
        """Return every resource ordered by identity."""
        result = await self._session.execute(select(Resource).order_by(Resource.id))
        return result.scalars().all()

    async def delete(self, resource: Resource) -> None:
        """Remove a resource (and its dependents via cascade)."""
        await self._session.delete(resource)
        await self._session.flush()

    async def add_rule(self, rule: AvailabilityRule) -> AvailabilityRule:
        """Persist a new availability rule."""
        self._session.add(rule)
        await self._session.flush()
        return rule

    async def list_rules(self, resource_id: int) -> Sequence[AvailabilityRule]:
        """Return the availability rules of a resource ordered by start."""
        result = await self._session.execute(
            select(AvailabilityRule)
            .where(AvailabilityRule.resource_id == resource_id)
            .order_by(AvailabilityRule.window_start)
        )
        return result.scalars().all()
