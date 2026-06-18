"""Domain layer for user-service."""

from __future__ import annotations

import datetime as dt
import uuid
from dataclasses import dataclass
from typing import Protocol


@dataclass
class UserProfile:
    id: uuid.UUID
    email: str
    native_language: str
    onboarding_complete: bool
    is_premium: bool
    created_at: dt.datetime


class UserRepository(Protocol):
    async def get(self, user_id: uuid.UUID) -> UserProfile | None: ...

    async def upsert(
        self, *, user_id: uuid.UUID, email: str, native_language: str
    ) -> UserProfile: ...

    async def update_profile(
        self,
        user_id: uuid.UUID,
        *,
        native_language: str | None = None,
        onboarding_complete: bool | None = None,
    ) -> UserProfile: ...
