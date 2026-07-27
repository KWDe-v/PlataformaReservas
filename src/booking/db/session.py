"""Engine e fábrica de sessões assíncronas do SQLAlchemy.

O engine é criado sob demanda a partir de :func:`booking.config.get_settings` e
cacheado no módulo. Testes podem substituir a dependência
:func:`get_session` da FastAPI por uma sessão ligada a um banco SQLite em
memória, sem tocar neste módulo.
"""
from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import StaticPool

from booking.config import get_settings

_engine: AsyncEngine | None = None
_sessionmaker: async_sessionmaker[AsyncSession] | None = None


def get_engine() -> AsyncEngine:
    """Return the process-wide async engine, creating it on first use.

    Para SQLite (usado nos testes) aplica-se ``StaticPool`` de modo que um banco
    em memória seja compartilhado por todas as conexões; para os demais bancos
    ativa-se ``pool_pre_ping`` (produção com PostgreSQL).
    """
    global _engine
    if _engine is None:
        settings = get_settings()
        url = settings.database_url
        kwargs: dict[str, Any] = {"future": True}
        if url.startswith("sqlite"):
            kwargs["connect_args"] = {"check_same_thread": False}
            if ":memory:" in url or url.endswith("://"):
                kwargs["poolclass"] = StaticPool
        else:
            kwargs["pool_pre_ping"] = True
        _engine = create_async_engine(url, **kwargs)
    return _engine


def get_sessionmaker() -> async_sessionmaker[AsyncSession]:
    """Return the session factory bound to the process-wide engine."""
    global _sessionmaker
    if _sessionmaker is None:
        _sessionmaker = async_sessionmaker(
            get_engine(), expire_on_commit=False, class_=AsyncSession
        )
    return _sessionmaker


def reset_engine() -> None:
    """Discard the cached engine/sessionmaker (used by tests)."""
    global _engine, _sessionmaker
    _engine = None
    _sessionmaker = None


async def get_session() -> AsyncIterator[AsyncSession]:
    """FastAPI dependency yielding a transactional session per request.

    A transação é confirmada quando o endpoint retorna sem erro e revertida em
    caso de exceção, garantindo atomicidade por requisição.
    """
    factory = get_sessionmaker()
    async with factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
