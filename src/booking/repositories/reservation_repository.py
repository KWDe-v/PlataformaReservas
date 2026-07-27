"""Repositório de reservas."""
from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from booking.models.reservation import ACTIVE_STATUSES, Reservation


class ReservationRepository:
    """Operações de persistência para :class:`Reservation`."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, reservation: Reservation) -> Reservation:
        """Persist a new reservation and flush to obtain its identity."""
        self._session.add(reservation)
        await self._session.flush()
        return reservation

    async def get_by_id(self, reservation_id: int) -> Reservation | None:
        """Return the reservation with ``reservation_id`` or ``None``."""
        return await self._session.get(Reservation, reservation_id)

    async def list_active_for_resource(self, resource_id: int) -> Sequence[Reservation]:
        """Return active (PENDING/CONFIRMED) reservations of a resource.

        Somente reservas ativas ocupam o recurso, portanto apenas elas contam
        para a verificação de overbooking.
        """
        result = await self._session.execute(
            select(Reservation)
            .where(Reservation.resource_id == resource_id)
            .where(Reservation.status.in_(ACTIVE_STATUSES))
            .order_by(Reservation.start)
        )
        return result.scalars().all()

    async def list_for_resource(self, resource_id: int) -> Sequence[Reservation]:
        """Return every reservation of a resource ordered by start."""
        result = await self._session.execute(
            select(Reservation)
            .where(Reservation.resource_id == resource_id)
            .order_by(Reservation.start)
        )
        return result.scalars().all()
