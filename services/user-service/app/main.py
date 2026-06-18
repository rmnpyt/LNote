"""user-service entrypoint."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from langnote_common.fastapi import register_error_handlers

from app.api.routes import internal_router, router
from app.core.config import get_settings
from app.core.security import build_jwks_cache


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.jwks_cache = build_jwks_cache(get_settings())
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title="LangNote user-service", version="0.1.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_error_handlers(app)
    app.include_router(router, tags=["users"])
    app.include_router(internal_router, tags=["internal"])

    @app.get("/health", tags=["meta"])
    async def health() -> dict[str, str]:
        return {"status": "ok", "service": "user"}

    return app


app = create_app()
