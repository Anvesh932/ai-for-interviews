"""Shared pytest fixtures.

Tests run on the host, so the container-style defaults (host "mysql") must be
overridden with localhost and the credentials from the repo-root .env — set as
environment variables BEFORE importing app modules, since Settings is cached.

The test database is the same MySQL server but tables are created/dropped per
session, so tests never depend on (or destroy) local development data.
"""

import os
from pathlib import Path

# --- environment must be configured before app imports -----------------------
ROOT_ENV = Path(__file__).resolve().parents[2] / ".env"


def _load_root_env() -> None:
    if ROOT_ENV.exists():
        for line in ROOT_ENV.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            os.environ.setdefault(key.strip(), value.strip())


_load_root_env()
# Container-style addresses from .env must be forced to localhost: tests run
# on the host, outside the Compose network.
os.environ["MYSQL_HOST"] = "localhost"
os.environ["CHROMA_HOST"] = "localhost"
os.environ["CHROMA_PORT"] = "8001"
os.environ["OPENAI_API_KEY"] = ""  # tests inject fakes instead

import pytest  # noqa: E402
import pytest_asyncio  # noqa: E402
from httpx import ASGITransport, AsyncClient  # noqa: E402

from app.db.session import Base, get_engine  # noqa: E402


@pytest_asyncio.fixture
async def client():
    from app.main import app

    async with get_engine().begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    async with get_engine().begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
def no_ai(monkeypatch):
    """Ensure AI calls fail loudly: no fakes installed."""
    monkeypatch.setenv("OPENAI_API_KEY", "")


@pytest.fixture
def fake_ai(monkeypatch):
    """Install fakes: deterministic embeddings + scripted LLM results."""
    from tests.fakes import FakeEmbeddings, FakeOpenAI, fake_parsed_resume, fake_recommendation

    # Results are consumed in order: 1 parse per ingestion, 1 per scoring run.
    # Three scripted results cover ingest + score + re-score (history test).
    fake_client = FakeOpenAI(
        parsed_results=[fake_parsed_resume(), fake_recommendation(88), fake_recommendation(74)]
    )
    monkeypatch.setattr("app.services.resume_parser.get_openai_client", lambda feature: fake_client)
    monkeypatch.setattr("app.services.scoring.get_openai_client", lambda feature: fake_client)
    monkeypatch.setattr("app.api.routes.screening.embed_texts", FakeEmbeddings())
    return fake_client
