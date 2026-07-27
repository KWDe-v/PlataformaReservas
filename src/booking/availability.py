"""Slot availability and overbooking prevention."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Slot:
    start: int  # epoch minutes
    end: int


def conflicts(existing: list[Slot], candidate: Slot) -> bool:
    """True if the candidate overlaps any existing reservation."""
    return any(s.start < candidate.end and candidate.start < s.end for s in existing)


def free_slots(day_start: int, day_end: int, taken: list[Slot], size: int) -> list[Slot]:
    """Enumerate fixed-size free slots within a day."""
    if size <= 0:
        raise ValueError("slot size must be positive")
    result: list[Slot] = []
    cursor = day_start
    while cursor + size <= day_end:
        candidate = Slot(cursor, cursor + size)
        if not conflicts(taken, candidate):
            result.append(candidate)
        cursor += size
    return result
