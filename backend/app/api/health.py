"""Health and readiness endpoints.

Two distinct contracts, mirroring Kubernetes liveness/readiness practice:

- GET /health  -> is this process alive? Touches no dependency, always cheap.
- GET /ready   -> can this process serve work? Checks MySQL and ChromaDB
                  connectivity and reports each dependency's state.

Interviewers ask about this split constantly; keeping it explicit is the point.
"""

import time

import httpx
from fastapi import APIRouter
from sqlalchemy import text

from app.core.config import get_settings
from app.db.session import get_engine

router = APIRouter()


@router.get("/health")
async def health() -> dict:
    return {"status": "ok"}


async def _check_mysql() -> str:
    try:
        engine = get_engine()
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return "up"
    except Exception:  # noqa: BLE001 — readiness must never 500 on a dep failure
        return "down"


async def _check_chroma() -> str:
    settings = get_settings()
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            response = await client.get(f"{settings.chroma_http_url}/api/v2/heartbeat")
        return "up" if response.status_code == 200 else "down"
    except Exception:  # noqa: BLE001
        return "down"


@router.get("/ready")
async def ready() -> dict:
    started = time.perf_counter()
    mysql_state, chroma_state = await _check_mysql(), await _check_chroma()
    return {
        "status": "ready" if mysql_state == "up" and chroma_state == "up" else "degraded",
        "checks": {"mysql": mysql_state, "chroma": chroma_state},
        "checked_in_ms": round((time.perf_counter() - started) * 1000, 1),
    }
