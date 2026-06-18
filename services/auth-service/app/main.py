"""auth-service entrypoint."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from langnote_common.fastapi import register_error_handlers

from app.api.routes import jwks_router, router
from app.core.config import get_settings
from app.core.security import KeyManager


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    # Load/generate the signing keypair once, at startup.
    app.state.keys = KeyManager(settings)
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title="LangNote auth-service", version="0.1.0", lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_error_handlers(app)
    app.include_router(router, tags=["auth"])
    app.include_router(jwks_router, tags=["jwks"])

    @app.get("/health", tags=["meta"])
    async def health() -> dict[str, str]:
        return {"status": "ok", "service": "auth"}

    return app


app = create_app()
