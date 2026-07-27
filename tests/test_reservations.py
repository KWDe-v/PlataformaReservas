"""Testes do ciclo de vida de reservas: overbooking, cancelamento e no-show."""
from __future__ import annotations

from httpx import AsyncClient


async def _make_resource(client: AsyncClient, headers: dict[str, str]) -> int:
    response = await client.post(
        "/resources", json={"name": "Quadra", "slot_size_minutes": 60}, headers=headers
    )
    assert response.status_code == 201, response.text
    return int(response.json()["id"])


async def test_create_reservation_ok(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    resource_id = await _make_resource(client, auth_headers)
    response = await client.post(
        "/reservations",
        json={"resource_id": resource_id, "start": 100, "end": 160},
        headers=auth_headers,
    )
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["status"] == "PENDING"
    assert body["start"] == 100


async def test_overbooking_returns_409(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    resource_id = await _make_resource(client, auth_headers)
    first = await client.post(
        "/reservations",
        json={"resource_id": resource_id, "start": 100, "end": 160},
        headers=auth_headers,
    )
    assert first.status_code == 201
    overlap = await client.post(
        "/reservations",
        json={"resource_id": resource_id, "start": 130, "end": 190},
        headers=auth_headers,
    )
    assert overlap.status_code == 409
    assert overlap.json()["error"]["code"] == "overbooking"


async def test_adjacent_reservation_allowed(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    resource_id = await _make_resource(client, auth_headers)
    await client.post(
        "/reservations",
        json={"resource_id": resource_id, "start": 100, "end": 160},
        headers=auth_headers,
    )
    adjacent = await client.post(
        "/reservations",
        json={"resource_id": resource_id, "start": 160, "end": 220},
        headers=auth_headers,
    )
    assert adjacent.status_code == 201


async def test_confirm_reservation(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    resource_id = await _make_resource(client, auth_headers)
    created = await client.post(
        "/reservations",
        json={"resource_id": resource_id, "start": 100, "end": 160},
        headers=auth_headers,
    )
    reservation_id = created.json()["id"]
    confirmed = await client.post(
        f"/reservations/{reservation_id}/confirm", headers=auth_headers
    )
    assert confirmed.status_code == 200
    assert confirmed.json()["status"] == "CONFIRMED"
    assert confirmed.json()["confirmed_at"] is not None


async def test_cancel_outside_window(
    client: AsyncClient, auth_headers: dict[str, str], now: int
) -> None:
    resource_id = await _make_resource(client, auth_headers)
    # Reserva começa daqui a 3 horas — bem além da janela de 60 minutos.
    start = now + 180
    created = await client.post(
        "/reservations",
        json={"resource_id": resource_id, "start": start, "end": start + 60},
        headers=auth_headers,
    )
    reservation_id = created.json()["id"]
    cancelled = await client.post(
        f"/reservations/{reservation_id}/cancel", headers=auth_headers
    )
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "CANCELLED"
    assert cancelled.json()["cancelled_at"] is not None


async def test_cancel_inside_window_blocked(
    client: AsyncClient, auth_headers: dict[str, str], now: int
) -> None:
    resource_id = await _make_resource(client, auth_headers)
    # Reserva começa em 30 minutos — dentro da janela mínima de 60 minutos.
    start = now + 30
    created = await client.post(
        "/reservations",
        json={"resource_id": resource_id, "start": start, "end": start + 60},
        headers=auth_headers,
    )
    reservation_id = created.json()["id"]
    blocked = await client.post(
        f"/reservations/{reservation_id}/cancel", headers=auth_headers
    )
    assert blocked.status_code == 409
    assert blocked.json()["error"]["code"] == "cancellation_policy"


async def test_mark_no_show_after_start(
    client: AsyncClient, auth_headers: dict[str, str], now: int
) -> None:
    resource_id = await _make_resource(client, auth_headers)
    # Reserva já começou (1 hora atrás).
    start = now - 60
    created = await client.post(
        "/reservations",
        json={"resource_id": resource_id, "start": start, "end": start + 30},
        headers=auth_headers,
    )
    reservation_id = created.json()["id"]
    no_show = await client.post(
        f"/reservations/{reservation_id}/no-show", headers=auth_headers
    )
    assert no_show.status_code == 200
    assert no_show.json()["status"] == "NO_SHOW"


async def test_no_show_before_start_rejected(
    client: AsyncClient, auth_headers: dict[str, str], now: int
) -> None:
    resource_id = await _make_resource(client, auth_headers)
    start = now + 180
    created = await client.post(
        "/reservations",
        json={"resource_id": resource_id, "start": start, "end": start + 60},
        headers=auth_headers,
    )
    reservation_id = created.json()["id"]
    rejected = await client.post(
        f"/reservations/{reservation_id}/no-show", headers=auth_headers
    )
    assert rejected.status_code == 422
    assert rejected.json()["error"]["code"] == "validation_error"
