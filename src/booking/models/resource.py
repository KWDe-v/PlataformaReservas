"""Modelo de recurso reservável."""
from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking.db.base import Base

if TYPE_CHECKING:
    from booking.models.availability_rule import AvailabilityRule
    from booking.models.reservation import Reservation


class Resource(Base):
    """Recurso agendável (sala, equipamento, profissional, etc.)."""

    __tablename__ = "resources"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    # Tamanho padrão do slot em minutos, usado para enumerar disponibilidade.
    slot_size_minutes: Mapped[int] = mapped_column(Integer, default=60, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )

    availability_rules: Mapped[list[AvailabilityRule]] = relationship(
        back_populates="resource", cascade="all, delete-orphan", lazy="selectin"
    )
    reservations: Mapped[list[Reservation]] = relationship(
        back_populates="resource", cascade="all, delete-orphan", lazy="selectin"
    )
