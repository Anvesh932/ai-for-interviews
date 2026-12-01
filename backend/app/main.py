"""FastAPI application factory for ai-for-interviews."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import health
from app.api.routes import interviews, screening, voice
from app.core.ai import MissingAIKeyError
from app.core.config import get_settings
from app.db.session import Base, get_engine
from app.models import models  # noqa: F401 — imported so metadata is registered


@asynccontextmanager
async def _lifespan(app: FastAPI):
    # Schema creation on startup (design decision #7 in add-resume-scoring:
    # create_all while the model churns; Alembic when it stabilizes).
    async with get_engine().begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="ai-for-interviews API",
        version="0.1.0",
        description="AI-powered HR screening platform: resume scoring, "
        "multi-agent interview orchestration, voice interview agents.",
        lifespan=_lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router, tags=["platform"])
    # No /api prefix here: the frontend's dev-server proxy strips /api before
    # forwarding, so backend routes are mounted at the root.
    app.include_router(screening.router)
    app.include_router(interviews.router)
    app.include_router(voice.router)

    @app.exception_handler(MissingAIKeyError)
    async def _missing_key_handler(request: Request, exc: MissingAIKeyError) -> JSONResponse:
        return JSONResponse(status_code=503, content={"detail": str(exc)})

    from app.services.voice import MissingSpeechKeyError

    @app.exception_handler(MissingSpeechKeyError)
    async def _missing_speech_key_handler(request: Request, exc: MissingSpeechKeyError) -> JSONResponse:
        return JSONResponse(status_code=503, content={"detail": str(exc)})

    return app


app = create_app()
