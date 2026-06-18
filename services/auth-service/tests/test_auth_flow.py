"""End-to-end-ish tests for auth-service using SQLite and a stubbed user-service.

Demonstrates the test pattern reused across services: override the DB to SQLite,
override outbound HTTP, drive the API with httpx.ASGITransport.
"""

from __future__ import annotations

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.api import deps
from app.infrastructure import repository
from app.infrastructure.db import Base, get_session
from app.main import create_app


@pytest_asyncio.fixture
async def client(monkeypatch, tmp_path):
    # SQLite in a temp file; aiosqlite for async.
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path/'auth.db'}")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    Session = async_sessionmaker(engine, expire_on_commit=False)

    async def _session_override():
        async with Session() as s:
            try:
                yield s
                await s.commit()
            except Exception:
                await s.rollback()
                raise

    # Stub the user-service provisioning call so register() doesn't hit the network.
    async def _noop_provision(settings):
        async def _inner(uid, email, lang):
            return None

        return _inner

    monkeypatch.setattr(deps, "make_provision_profile", _noop_provision)

    app = create_app()
    app.dependency_overrides[get_session] = _session_override
    # Trigger lifespan so app.state.keys exists.
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        async with app.router.lifespan_context(app):
            yield c
    await engine.dispose()


@pytest.mark.asyncio
async def test_register_login_refresh_and_jwks(client: AsyncClient):
    reg = await client.post(
        "/auth/register",
        json={"email": "a@b.com", "password": "supersecret", "native_language": "en"},
    )
    assert reg.status_code == 201, reg.text
    tokens = reg.json()["tokens"]
    assert tokens["access_token"] and tokens["refresh_token"]

    # Duplicate registration is rejected.
    dup = await client.post(
        "/auth/register",
        json={"email": "a@b.com", "password": "supersecret", "native_language": "en"},
    )
    assert dup.status_code == 422

    login = await client.post("/auth/login", json={"email": "a@b.com", "password": "supersecret"})
    assert login.status_code == 200

    bad = await client.post("/auth/login", json={"email": "a@b.com", "password": "wrong"})
    assert bad.status_code == 401

    refreshed = await client.post(
        "/auth/refresh", json={"refresh_token": tokens["refresh_token"]}
    )
    assert refreshed.status_code == 200

    jwks = await client.get("/.well-known/jwks.json")
    assert jwks.status_code == 200
    assert jwks.json()["keys"][0]["kid"] == "auth-key-1"
