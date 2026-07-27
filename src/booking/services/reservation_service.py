"""Serviço de reservas: anti-overbooking, cancelamento e no-show."""
from __future__ import annotations

from datetime import UTC, datetime

from booking.availability import Slot, conflicts
from booking.clock import now_minutes
from booking.config import get_settings
from booking.core.exceptions import (
    CancellationPolicyError,
    InvalidTransitionError,
    NotFoundError,
    OverbookingError,
    ValidationError,
)
from booking.logging import get_logger
from booking.models.reservation import ACTIVE_STATUSES, Reservation, ReservationStatus
from booking.repositories.reservation_repository import ReservationRepository
from booking.repositories.resource_repository import ResourceRepository
from booking.schemas.reservation import ReservationCreate
from booking.services.webhook_service import WebhookService
from booking.tasks import send_confirmation

log = get_logger(__name__)


class ReservationService:
    """Casos de uso de reservas."""

    def __init__(
        self,
        reservations: ReservationRepository,
        resources: ResourceRepository,
        webhooks: WebhookService,
    ) -> None:
        self._reservations = reservations
        self._resources = resources
        self._webhooks = webhooks

    async def create(self, user_id: int, data: ReservationCreate) -> Reservation:
        """Create a reservation, rejecting overlaps to prevent overbooking."""
        resource = await self._resources.get_by_id(data.resource_id)
        if resource is None:
            raise NotFoundError("recurso não encontrado")

        active = await self._reservations.list_active_for_resource(data.resource_id)
        taken = [Slot(r.start, r.end) for r in active]
        if conflicts(taken, Slot(data.start, data.end)):
            log.warning(
                "reservation.overbooking_blocked",
                resource_id=data.resource_id,
                start=data.start,
                end=data.end,
            )
            raise OverbookingError("intervalo indisponível: conflito com reserva existente")

        reservation = Reservation(
            resource_id=data.resource_id,
            user_id=user_id,
            start=data.start,
            end=data.end,
            status=ReservationStatus.PENDING,
        )
        await self._reservations.add(reservation)
        log.info("reservation.created", reservation_id=reservation.id, user_id=user_id)

        send_confirmation.delay(reservation.id, str(user_id), reservation.start, reservation.end)
        await self._webhooks.dispatch("reservation.created", self._event_payload(reservation))
        return reservation

    async def get(self, reservation_id: int) -> Reservation:
        """Return a reservation or raise :class:`NotFoundError`."""
        reservation = await self._reservations.get_by_id(reservation_id)
        if reservation is None:
            raise NotFoundError("reserva não encontrada")
        return reservation

    async def confirm(self, reservation_id: int) -> Reservation:
        """Confirm a pending reservation."""
        reservation = await self.get(reservation_id)
        if reservation.status is not ReservationStatus.PENDING:
            raise InvalidTransitionError("apenas reservas pendentes podem ser confirmadas")
        reservation.status = ReservationStatus.CONFIRMED
        reservation.confirmed_at = datetime.now(UTC)
        log.info("reservation.confirmed", reservation_id=reservation.id)
        await self._webhooks.dispatch("reservation.confirmed", self._event_payload(reservation))
        return reservation

    async def cancel(self, reservation_id: int, *, now: int | None = None) -> Reservation:
        """Cancel a reservation, honoring the minimum cancellation window."""
        reservation = await self.get(reservation_id)
        if reservation.status not in ACTIVE_STATUSES:
            raise InvalidTransitionError("apenas reservas ativas podem ser canceladas")

        current = now_minutes() if now is None else now
        window = get_settings().cancellation_window_minutes
        if reservation.start - current < window:
            log.warning(
                "reservation.cancellation_blocked",
                reservation_id=reservation.id,
                minutes_until_start=reservation.start - current,
                window=window,
            )
            raise CancellationPolicyError(
                f"cancelamento exige antecedência mínima de {window} minutos"
            )

        reservation.status = ReservationStatus.CANCELLED
        reservation.cancelled_at = datetime.now(UTC)
        log.info("reservation.cancelled", reservation_id=reservation.id)
        await self._webhooks.dispatch("reservation.cancelled", self._event_payload(reservation))
        return reservation

    async def mark_no_show(self, reservation_id: int, *, now: int | None = None) -> Reservation:
        """Mark a confirmed reservation whose start has passed as no-show."""
        reservation = await self.get(reservation_id)
        if reservation.status not in ACTIVE_STATUSES:
            raise InvalidTransitionError("apenas reservas ativas podem virar no-show")

        current = now_minutes() if now is None else now
        if current < reservation.start:
            raise ValidationError("no-show só pode ser marcado após o início da reserva")

        reservation.status = ReservationStatus.NO_SHOW
        log.info("reservation.no_show", reservation_id=reservation.id)
        await self._webhooks.dispatch("reservation.no_show", self._event_payload(reservation))
        return reservation

    @staticmethod
    def _event_payload(reservation: Reservation) -> dict[str, object]:
        """Serialize a reservation into a webhook event payload."""
        return {
            "reservation_id": reservation.id,
            "resource_id": reservation.resource_id,
            "user_id": reservation.user_id,
            "start": reservation.start,
            "end": reservation.end,
            "status": reservation.status.value,
        }
