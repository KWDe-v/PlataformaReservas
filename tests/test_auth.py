"""Testes de autenticação e proteção de escrita."""
from __future__ import annotations

from httpx import AsyncClient


async def test_register_and_login(client: AsyncClient) -> None:
    creds = {"email": "alice@example.com", "password": "supersecret"}
    register = await client.post("/auth/register", json=creds)
    assert register.status_code == 201
    assert register.json()["email"] == "alice@example.com"

    token = await client.post(
        "/auth/token", data={"username": creds["email"], "password": creds["password"]}
    )
    assert token.status_code == 200
    assert token.json()["token_type"] == "bearer"


async def test_duplicate_email_conflicts(client: AsyncClient) -> None:
    creds = {"email": "bob@example.com", "password": "supersecret"}
    assert (await client.post("/auth/register", json=creds)).status_code == 201
    duplicate = await client.post("/auth/register", json=creds)
    assert duplicate.status_code == 409
    assert duplicate.json()["error"]["code"] == "conflict"


async def test_invalid_credentials(client: AsyncClient) -> None:
    creds = {"email": "carol@example.com", "password": "supersecret"}
    await client.post("/auth/register", json=creds)
    bad = await client.post(
        "/auth/token", data={"username": creds["email"], "password": "wrong-password"}
    )
    assert bad.status_code == 401


async def test_write_requires_authentication(client: AsyncClient) -> None:
    response = await client.post("/resources", json={"name": "Sala"})
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "authentication_error"
