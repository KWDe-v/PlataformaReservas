"""Endpoints de reservas."""
from __future__ import annotations

from fastapi import APIRouter, status

from booking.core.deps import CurrentUser, ReservationServiceDep
from booking.schemas.reservation import ReservationCreate, ReservationRead

router = APIRouter(prefix="/reservations", tags=["reservations"])


@router.post("", response_model=ReservationRead, status_code=status.HTTP_201_CREATED)
async def create_reservation(
    data: ReservationCreate, service: ReservationServiceDep, user: CurrentUser
) -> ReservationRead:
    """Criar uma reserva com prevenção de overbooking (409 em conflito)."""
    reservation = await service.create(user.id, data)
    return ReservationRead.model_validate(reservation)


@router.get("/{reservation_id}", response_model=ReservationRead)
async def get_reservation(
    reservation_id: int, service: ReservationServiceDep, _: CurrentUser
) -> ReservationRead:
    """Obter uma reserva pelo identificador."""
    reservation = await service.get(reservation_id)
    return ReservationRead.model_validate(reservation)


@router.post("/{reservation_id}/confirm", response_model=ReservationRead)
async def confirm_reservation(
    reservation_id: int, service: ReservationServiceDep, _: CurrentUser
) -> ReservationRead:
    """Confirmar uma reserva pendente."""
    reservation = await service.confirm(reservation_id)
    return ReservationRead.model_validate(reservation)


@router.post("/{reservation_id}/cancel", response_model=ReservationRead)
async def cancel_reservation(
    reservation_id: int, service: ReservationServiceDep, _: CurrentUser
) -> ReservationRead:
    """Cancelar uma reserva respeitando a janela mínima (409 se violada)."""
    reservation = await service.cancel(reservation_id)
    return ReservationRead.model_validate(reservation)


@router.post("/{reservation_id}/no-show", response_model=ReservationRead)
async def mark_no_show(
    reservation_id: int, service: ReservationServiceDep, _: CurrentUser
) -> ReservationRead:
    """Marcar uma reserva como no-show após o horário de início."""
    reservation = await service.mark_no_show(reservation_id)
    return ReservationRead.model_validate(reservation)
