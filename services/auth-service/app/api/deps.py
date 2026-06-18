"""FastAPI dependency providers for auth-service.

Wires the request-scoped session into a repository, then into the AuthService.
The KeyManager is a singleton stored on app state (created at startup).
"""

from __future__ import annotations

from typing import Annotated

import httpx
from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.security import KeyManager
from app.infrastructure.db import get_session
from app.infrastructure.repository import SqlCredentialRepository
from app.services.auth_service import AuthService

SettingsDep = Annotated[Settings, Depends(get_settings)]
SessionDep = Annotated[AsyncSession, Depends(get_session)]


def get_keys(request: Request) -> KeyManager:
    return request.app.state.keys


KeysDep = Annotated[KeyManager, Depends(get_keys)]


def get_auth_service(
    session: SessionDep, keys: KeysDep, settings: SettingsDep
) -> AuthService:
    repo = SqlCredentialRepository(session)
    return AuthService(repo=repo, keys=keys, settings=settings)


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]


def make_provision_profile(settings: Settings):
    """Returns an async callable that upserts a profile in user-service."""

    async def _provision(user_id: str, email: str, native_language: str) -> None:
        async with httpx.AsyncClient(base_url=settings.user_service_url, timeout=5.0) as client:
            await client.put(
                f"/internal/users/{user_id}",
                json={"email": email, "native_language": native_language},
            )

    return _provision
