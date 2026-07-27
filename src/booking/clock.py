"""Time helpers shared across the domain.

O domínio representa instantes como *minutos de época* (epoch minutes): o número
de minutos inteiros decorridos desde 1970-01-01T00:00:00Z. Essa unidade é a mesma
consumida por :mod:`booking.availability` e mantém a aritmética de slots trivial.
"""
from __future__ import annotations

from datetime import UTC, datetime

MINUTE_SECONDS = 60


def now_minutes() -> int:
    """Return the current UTC instant expressed in epoch minutes."""
    return int(datetime.now(UTC).timestamp()) // MINUTE_SECONDS


def minutes_to_datetime(minutes: int) -> datetime:
    """Convert epoch minutes back into an aware UTC ``datetime``."""
    return datetime.fromtimestamp(minutes * MINUTE_SECONDS, tz=UTC)
