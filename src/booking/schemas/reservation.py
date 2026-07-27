"""Schemas de reservas."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from booking.models.reservation import ReservationStatus


class ReservationCreate(BaseModel):
    """Pedido de criação de reserva."""

    resource_id: int = Field(gt=0)
    start: int = Field(ge=0, description="Início em minutos de época.")
    end: int = Field(gt=0, description="Fim em minutos de época.")

    @model_validator(mode="after")
    def _check_order(self) -> ReservationCreate:
        if self.end <= self.start:
            raise ValueError("end deve ser maior que start")
        return self


class ReservationRead(BaseModel):
    """Representação de uma reserva."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    resource_id: int
    user_id: int
    start: int
    end: int
    status: ReservationStatus
    created_at: datetime
    confirmed_at: datetime | None
    cancelled_at: datetime | None
