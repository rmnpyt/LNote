"""Application/use-case layer for user-service."""

from __future__ import annotations

import uuid

from app.domain.models import UserProfile, UserRepository


class UserService:
    def __init__(self, repo: UserRepository) -> None:
        self._repo = repo

    async def get_me(self, user_id: str) -> UserProfile | None:
        return await self._repo.get(uuid.UUID(user_id))

    async def upsert(self, user_id: str, *, email: str, native_language: str) -> UserProfile:
        return await self._repo.upsert(
            user_id=uuid.UUID(user_id), email=email, native_language=native_language
        )

    async def update_profile(
        self,
        user_id: str,
        *,
        native_language: str | None,
        onboarding_complete: bool | None,
    ) -> UserProfile:
        return await self._repo.update_profile(
            uuid.UUID(user_id),
            native_language=native_language,
            onboarding_complete=onboarding_complete,
        )
