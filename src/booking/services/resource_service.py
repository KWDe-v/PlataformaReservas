"""Serviço de recursos e cálculo de disponibilidade."""
from __future__ import annotations

from collections.abc import Sequence

from booking.availability import Slot, free_slots
from booking.core.exceptions import NotFoundError, ValidationError
from booking.logging import get_logger
from booking.models.availability_rule import AvailabilityRule
from booking.models.resource import Resource
from booking.repositories.reservation_repository import ReservationRepository
from booking.repositories.resource_repository import ResourceRepository
from booking.schemas.resource import ResourceCreate, ResourceUpdate

log = get_logger(__name__)


class ResourceService:
    """Casos de uso de recursos."""

    def __init__(
        self, resources: ResourceRepository, reservations: ReservationRepository
    ) -> None:
        self._resources = resources
        self._reservations = reservations

    async def create(self, data: ResourceCreate) -> Resource:
        """Create a new bookable resource."""
        resource = Resource(
            name=data.name,
            description=data.description,
            slot_size_minutes=data.slot_size_minutes,
        )
        await self._resources.add(resource)
        log.info("resource.created", resource_id=resource.id, name=resource.name)
        return resource

    async def list_all(self) -> Sequence[Resource]:
        """Return every resource."""
        return await self._resources.list_all()

    async def get(self, resource_id: int) -> Resource:
        """Return a resource or raise :class:`NotFoundError`."""
        resource = await self._resources.get_by_id(resource_id)
        if resource is None:
            raise NotFoundError("recurso não encontrado")
        return resource

    async def update(self, resource_id: int, data: ResourceUpdate) -> Resource:
        """Apply a partial update to a resource."""
        resource = await self.get(resource_id)
        if data.name is not None:
            resource.name = data.name
        if data.description is not None:
            resource.description = data.description
        if data.slot_size_minutes is not None:
            resource.slot_size_minutes = data.slot_size_minutes
        log.info("resource.updated", resource_id=resource.id)
        return resource

    async def delete(self, resource_id: int) -> None:
        """Delete a resource and its dependents."""
        resource = await self.get(resource_id)
        await self._resources.delete(resource)
        log.info("resource.deleted", resource_id=resource_id)

    async def add_availability_rule(
        self, resource_id: int, window_start: int, window_end: int
    ) -> AvailabilityRule:
        """Attach an availability window to a resource."""
        resource = await self.get(resource_id)
        if window_end <= window_start:
            raise ValidationError("window_end deve ser maior que window_start")
        rule = AvailabilityRule(
            resource_id=resource.id, window_start=window_start, window_end=window_end
        )
        await self._resources.add_rule(rule)
        log.info("resource.rule_added", resource_id=resource_id, rule_id=rule.id)
        return rule

    async def availability(self, resource_id: int) -> list[Slot]:
        """Compute the free slots of a resource.

        Combina cada janela de disponibilidade do recurso com as reservas ativas,
        reutilizando :func:`booking.availability.free_slots`.
        """
        resource = await self.get(resource_id)
        rules = await self._resources.list_rules(resource_id)
        active = await self._reservations.list_active_for_resource(resource_id)
        taken = [Slot(r.start, r.end) for r in active]
        slots: list[Slot] = []
        for rule in rules:
            slots.extend(
                free_slots(
                    rule.window_start, rule.window_end, taken, resource.slot_size_minutes
                )
            )
        return slots
