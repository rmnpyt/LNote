"""Generate shared per-service files for downstream (token-verifying) services."""
import sys, pathlib, textwrap

svc = sys.argv[1]          # e.g. note-service
port = sys.argv[2]
db   = sys.argv[3]         # e.g. note_db
prefix = sys.argv[4]       # env prefix, e.g. NOTE
base = pathlib.Path(f"services/{svc}")

# ---- config.py ----
(base/"app/core/config.py").write_text(f'''\
"""Configuration for {svc}."""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="{prefix}_", extra="ignore")

    database_url: str = Field(
        default="postgresql+asyncpg://langnote:langnote@localhost:5432/{db}"
    )

    # Token verification (downstream service).
    auth_jwks_url: str = "http://auth-service:8001/.well-known/jwks.json"
    issuer: str = "langnote-auth"
    audience: str = "langnote"

    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])


@lru_cache
def get_settings() -> Settings:
    return Settings()
''')

# ---- db.py ----
(base/"app/infrastructure/db.py").write_text('''\
"""SQLAlchemy 2.x async database wiring."""

from __future__ import annotations

from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.core.config import get_settings


class Base(DeclarativeBase):
    pass


_settings = get_settings()
engine = create_async_engine(_settings.database_url, echo=False, pool_pre_ping=True)
SessionFactory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def get_session() -> AsyncIterator[AsyncSession]:
    async with SessionFactory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
''')

# ---- security/auth dependency ----
(base/"app/core/security.py").write_text('''\
"""Access-token verification for a downstream service.

Holds a process-wide JWKS cache that fetches auth-service's public keys via httpx
and verifies tokens locally with langnote_common.
"""

from __future__ import annotations

from typing import Annotated

import httpx
from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from langnote_common import JWKSCache, TokenClaims, verify_access_token

from app.core.config import Settings, get_settings

_bearer = HTTPBearer(auto_error=True)


def build_jwks_cache(settings: Settings) -> JWKSCache:
    def _fetch() -> dict:
        resp = httpx.get(settings.auth_jwks_url, timeout=5.0)
        resp.raise_for_status()
        return resp.json()

    return JWKSCache(_fetch)


def get_current_claims(
    request: Request,
    creds: Annotated[HTTPAuthorizationCredentials, Depends(_bearer)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> TokenClaims:
    cache: JWKSCache = request.app.state.jwks_cache
    return verify_access_token(
        creds.credentials,
        cache=cache,
        issuer=settings.issuer,
        audience=settings.audience,
    )


CurrentClaims = Annotated[TokenClaims, Depends(get_current_claims)]
''')

# ---- migrations env.py + template ----
(base/"migrations/env.py").write_text(f'''\
"""Alembic async migration environment for {svc}."""

from __future__ import annotations

import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy.ext.asyncio import async_engine_from_config
from sqlalchemy import pool

from app.core.config import get_settings
from app.infrastructure.db import Base
from app.infrastructure import models  # noqa: F401

config = context.config
if config.config_file_name:
    fileConfig(config.config_file_name)

config.set_main_option("sqlalchemy.url", get_settings().database_url)
target_metadata = Base.metadata


def do_run_migrations(connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata, compare_type=True)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {{}}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_offline() -> None:
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_async_migrations())
''')

(base/"migrations/script.py.mako").write_text('''\
"""${message}

Revision ID: ${up_revision}
Revises: ${down_revision | comma,n}
Create Date: ${create_date}
"""
from alembic import op
import sqlalchemy as sa
${imports if imports else ""}

revision = ${repr(up_revision)}
down_revision = ${repr(down_revision)}
branch_labels = ${repr(branch_labels)}
depends_on = ${repr(depends_on)}


def upgrade() -> None:
    ${upgrades if upgrades else "pass"}


def downgrade() -> None:
    ${downgrades if downgrades else "pass"}
''')

# ---- requirements ----
extra = ""
(base/"requirements.txt").write_text('''\
fastapi>=0.111
uvicorn[standard]>=0.30
sqlalchemy>=2.0.30
asyncpg>=0.29
alembic>=1.13
pydantic>=2.6
pydantic-settings>=2.2
pyjwt[crypto]>=2.8
cryptography>=42.0
httpx>=0.27
''' + extra)
(base/"requirements-dev.txt").write_text("-r requirements.txt\npytest>=8.2\npytest-asyncio>=0.23\naiosqlite>=0.20\n")

print(f"common files generated for {svc}")
