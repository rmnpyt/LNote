"""gateway-service entrypoint."""

from __future__ import annotations

from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.proxy import router
from app.core.config import get_settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    # Share a single AsyncClient across all requests for connection pooling.
    async with httpx.AsyncClient(timeout=settings.upstream_timeout) as client:
        app.state.http_client = client
        yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="LangNote API Gateway",
        version="0.1.0",
        description=(
            "Single entry-point that reverse-proxies requests to the appropriate "
            "downstream microservice.  JWT validation is left to each downstream "
            "service for v1; the gateway forwards the Authorization header unchanged."
        ),
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health", tags=["meta"])
    async def health() -> dict[str, str]:
        return {"status": "ok", "service": "gateway"}

    # Mount the proxy router AFTER /health so the health endpoint is never proxied.
    app.include_router(router)

    return app


app = create_app()
