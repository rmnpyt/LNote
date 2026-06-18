"""Reverse-proxy router.

Every incoming request is forwarded verbatim to the appropriate upstream service.
The Authorization header (and all other headers) are passed through unchanged so
downstream services can still verify JWTs directly — the gateway does NOT validate
tokens.  Centralising auth validation in the gateway is a future hardening step.

Route table
-----------
/auth/**        → auth-service
/users/**       → user-service
/notebooks/**   → notebook-service
/notes/**       → note-service
/ai/**          → ai-service
/.well-known/** → auth-service   (JWKS endpoint)
"""

from __future__ import annotations

import httpx
from fastapi import APIRouter, Request, Response
from fastapi.responses import StreamingResponse

from app.core.config import get_settings

router = APIRouter()

# Ordered list of (path_prefix, upstream_url_getter).
# First match wins, so more specific prefixes must come before shorter ones.
_ROUTES: list[tuple[str, str]] = []


def _build_routes() -> list[tuple[str, str]]:
    s = get_settings()
    return [
        ("/.well-known", s.auth_service_url),
        ("/auth", s.auth_service_url),
        ("/users", s.user_service_url),
        ("/notebooks", s.notebook_service_url),
        ("/notes", s.note_service_url),
        ("/ai", s.ai_service_url),
    ]


def _upstream_url(path: str) -> str | None:
    routes = _build_routes()
    for prefix, base in routes:
        if path == prefix or path.startswith(prefix + "/") or path.startswith(prefix + "?"):
            return base
    return None


# A single shared async client is created at app startup via the lifespan hook in
# main.py and stored on app.state.  Routes grab it from there via the Request object.

_HOP_BY_HOP = frozenset(
    [
        "connection",
        "keep-alive",
        "proxy-authenticate",
        "proxy-authorization",
        "te",
        "trailers",
        "transfer-encoding",
        "upgrade",
        # Strip host so upstream receives the correct Host header
        "host",
    ]
)


def _filter_headers(headers: dict[str, str]) -> dict[str, str]:
    return {k: v for k, v in headers.items() if k.lower() not in _HOP_BY_HOP}


async def _proxy(request: Request) -> Response:
    base = _upstream_url(request.url.path)
    if base is None:
        return Response(
            content='{"detail":"no upstream route for this path"}',
            status_code=404,
            media_type="application/json",
        )

    # Re-assemble the full upstream URL preserving query string.
    upstream = base.rstrip("/") + request.url.path
    if request.url.query:
        upstream = f"{upstream}?{request.url.query}"

    client: httpx.AsyncClient = request.app.state.http_client
    headers = _filter_headers(dict(request.headers))

    body = await request.body()

    try:
        upstream_response = await client.request(
            method=request.method,
            url=upstream,
            headers=headers,
            content=body,
        )
    except httpx.TimeoutException:
        return Response(
            content='{"detail":"upstream timeout"}',
            status_code=504,
            media_type="application/json",
        )
    except httpx.ConnectError:
        return Response(
            content='{"detail":"upstream unavailable"}',
            status_code=503,
            media_type="application/json",
        )

    # Stream the response back.  Strip hop-by-hop headers from the upstream reply too.
    response_headers = _filter_headers(dict(upstream_response.headers))

    return Response(
        content=upstream_response.content,
        status_code=upstream_response.status_code,
        headers=response_headers,
        media_type=upstream_response.headers.get("content-type"),
    )


# Register a catch-all for every HTTP method on every path.
# FastAPI requires explicit method registration; we register the common REST verbs.
for _method in ("GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"):
    router.add_api_route(
        "/{full_path:path}",
        _proxy,
        methods=[_method],
        include_in_schema=False,
    )
