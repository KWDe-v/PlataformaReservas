"""Fixtures compartilhadas: banco SQLite async, cliente HTTP e Celery eager.

As variáveis de ambiente são definidas no topo do módulo — antes de qualquer
import do pacote ``booking`` — para que as configurações e o Celery já sejam
carregados no modo apropriado para testes (SQLite em memória + execução
síncrona das tasks).
"""
from __future__ import annotations

import os

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite://")
os.environ.setdefault("CELERY_TASK_ALWAYS_EAGER", "true")
os.environ.setdefault("JWT_SECRET", "test-secret-key-with-enough-length-1234")
os.environ.setdefault("CANCELLATION_WINDOW_MINUTES", "60")

from collections.abc import AsyncIterator

import pytest
import pytest_asyncio

pytest.importorskip("httpx")
pytest.importorskip("aiosqlite")

from httpx import ASGITransport, AsyncClient

from booking.clock import now_minutes
from booking.config import get_settings
from booking.db.base import Base
from booking.db.session import get_engine, reset_engine
from booking.main import app

get_settings.cache_clear()


@pytest_asyncio.fixture
async def client() -> AsyncIterator[AsyncClient]:
    """Yield an HTTP client bound to the app over a fresh in-memory database."""
    reset_engine()
    engine = get_engine()
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as http_client:
        yield http_client

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
    await engine.dispose()
    reset_engine()


@pytest_asyncio.fixture
async def auth_headers(client: AsyncClient) -> dict[str, str]:
    """Register a user, log in and return an Authorization header."""
    credentials = {"email": "user@example.com", "password": "supersecret"}
    register = await client.post("/auth/register", json=credentials)
    assert register.status_code == 201, register.text
    token_response = await client.post(
        "/auth/token",
        data={"username": credentials["email"], "password": credentials["password"]},
    )
    assert token_response.status_code == 200, token_response.text
    token = token_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def now() -> int:
    """Current instant in epoch minutes, for building relative reservations."""
    return now_minutes()
