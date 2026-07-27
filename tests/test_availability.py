from booking.availability import Slot, conflicts, free_slots


def test_conflicts() -> None:
    existing = [Slot(0, 60)]
    assert conflicts(existing, Slot(30, 90))
    assert not conflicts(existing, Slot(60, 120))


def test_free_slots() -> None:
    taken = [Slot(60, 120)]
    slots = free_slots(0, 180, taken, 60)
    assert slots == [Slot(0, 60), Slot(120, 180)]
