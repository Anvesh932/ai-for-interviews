"""SQLAlchemy async engine and session factory for MySQL.

The engine is created once per process; sessions are dependency-injected into
routes so each request gets a scoped transaction that is always closed.

The pool is NullPool on purpose: asyncmy connections bind to the event loop
that created them, so a default QueuePool breaks the moment more than one loop
touches the engine — pytest-asyncio creates a fresh loop per test, and a pooled
connection from a previous loop fails with "attached to a different loop".
SQLAlchemy's documented answer for multi-loop processes is NullPool; at this
app's scale, opening a connection per request costs nothing meaningful.
"""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import NullPool

from app.core.config import get_settings


class Base(DeclarativeBase):
    """Declarative base for all ORM models."""


_engine = None
_session_factory = None


def get_engine():
    global _engine
    if _engine is None:
        _engine = create_async_engine(get_settings().mysql_url, poolclass=NullPool)
    return _engine


def get_session_factory() -> async_sessionmaker[AsyncSession]:
    global _session_factory
    if _session_factory is None:
        _session_factory = async_sessionmaker(get_engine(), expire_on_commit=False)
    return _session_factory


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with get_session_factory()() as session:
        yield session
