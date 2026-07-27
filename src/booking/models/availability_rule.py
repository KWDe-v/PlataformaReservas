"""Modelo de janela de disponibilidade de um recurso."""
from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking.db.base import Base

if TYPE_CHECKING:
    from booking.models.resource import Resource


class AvailabilityRule(Base):
    """Janela contígua (em minutos de época) em que o recurso pode ser reservado.

    A enumeração de slots livres combina todas as regras do recurso com as
    reservas ativas, reutilizando :func:`booking.availability.free_slots`.
    """

    __tablename__ = "availability_rules"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    resource_id: Mapped[int] = mapped_column(
        ForeignKey("resources.id", ondelete="CASCADE"), index=True, nullable=False
    )
    # Início e fim da janela, em minutos de época (epoch minutes).
    window_start: Mapped[int] = mapped_column(Integer, nullable=False)
    window_end: Mapped[int] = mapped_column(Integer, nullable=False)

    resource: Mapped[Resource] = relationship(back_populates="availability_rules")
