"""Gateway proxy tests.

These tests start the gateway app with a mocked httpx.AsyncClient so no real
upstream services are needed.  The client is replaced by a respx mock that
returns canned responses for each route prefix.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.core.config import Settings, get_settings


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


class _StubTransport(httpx.AsyncBaseTransport):
    """Returns a minimal 200 JSON response for any request."""

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"upstream": str(request.url)})


import httpx


@pytest.fixture()
def app():
    # Override settings so all upstreams point to predictable fake URLs.
    def _settings():
        return Settings(
            auth_service_url="http://fake-auth",
            user_service_url="http://fake-user",
            notebook_service_url="http://fake-notebook",
            note_service_url="http://fake-note",
            ai_service_url="http://fake-ai",
        )

    application = create_app()
    application.dependency_overrides[get_settings] = _settings

    # Inject a stub HTTP client that doesn't make real network calls.
    async def _lifespan(app):
        async with httpx.AsyncClient(transport=_StubTransport()) as client:
            app.state.http_client = client
            yield

    application.router.lifespan_context = _lifespan
    return application


@pytest.fixture()
def client(app):
    with TestClient(app, raise_server_exceptions=True) as c:
        yield c


# ---------------------------------------------------------------------------
# Route resolution tests
# ---------------------------------------------------------------------------


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["service"] == "gateway"


def test_unknown_path_returns_404(client):
    r = client.get("/unknown/path/that/has/no/route")
    assert r.status_code == 404


@pytest.mark.parametrize(
    "path,expected_upstream",
    [
        ("/auth/login", "http://fake-auth"),
        ("/.well-known/jwks.json", "http://fake-auth"),
        ("/users/me", "http://fake-user"),
        ("/notebooks", "http://fake-notebook"),
        ("/notes", "http://fake-note"),
        ("/ai/explain", "http://fake-ai"),
    ],
)
def test_route_forwarding(client, path, expected_upstream):
    r = client.get(path)
    assert r.status_code == 200
    body = r.json()
    assert body["upstream"].startswith(expected_upstream)
