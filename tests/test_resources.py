"""Testes de recursos e cálculo de disponibilidade."""
from __future__ import annotations

from httpx import AsyncClient


async def _create_resource(client: AsyncClient, headers: dict[str, str]) -> int:
    response = await client.post(
        "/resources",
        json={"name": "Sala A", "description": "Sala de reuniões", "slot_size_minutes": 60},
        headers=headers,
    )
    assert response.status_code == 201, response.text
    return int(response.json()["id"])


async def test_create_and_get_resource(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    resource_id = await _create_resource(client, auth_headers)
    fetched = await client.get(f"/resources/{resource_id}")
    assert fetched.status_code == 200
    assert fetched.json()["name"] == "Sala A"


async def test_get_missing_resource_returns_404(client: AsyncClient) -> None:
    response = await client.get("/resources/9999")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


async def test_availability_uses_free_slots(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    resource_id = await _create_resource(client, auth_headers)
    # Janela de 3 horas (0..180) com slots de 60 minutos => 3 slots livres.
    rule = await client.post(
        f"/resources/{resource_id}/availability-rules",
        json={"window_start": 0, "window_end": 180},
        headers=auth_headers,
    )
    assert rule.status_code == 201

    availability = await client.get(f"/resources/{resource_id}/availability")
    assert availability.status_code == 200
    slots = availability.json()
    assert slots == [
        {"start": 0, "end": 60},
        {"start": 60, "end": 120},
        {"start": 120, "end": 180},
    ]


async def test_availability_excludes_active_reservation(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    resource_id = await _create_resource(client, auth_headers)
    await client.post(
        f"/resources/{resource_id}/availability-rules",
        json={"window_start": 0, "window_end": 180},
        headers=auth_headers,
    )
    created = await client.post(
        "/reservations",
        json={"resource_id": resource_id, "start": 60, "end": 120},
        headers=auth_headers,
    )
    assert created.status_code == 201

    availability = await client.get(f"/resources/{resource_id}/availability")
    slots = availability.json()
    # O slot [60, 120] fica indisponível por causa da reserva ativa.
    assert {"start": 60, "end": 120} not in slots
    assert {"start": 0, "end": 60} in slots
