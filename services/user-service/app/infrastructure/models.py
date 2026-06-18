"""ORM model + repository for user profiles."""

from __future__ import annotations

import datetime as dt
import uuid

from langnote_common.errors import NotFoundError
from sqlalchemy import Boolean, DateTime, String, func
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from app.domain.models import UserProfile
from app.infrastructure.db import Base


class UserORM(Base):
    __tablename__ = "users"

    # id matches the credential id minted by auth-service.
    id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    email: Mapped[str] = mapped_column(String(320), unique=True, nullable=False)
    native_language: Mapped[str] = mapped_column(String(10), nullable=False)
    onboarding_complete: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_premium: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[dt.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    def to_domain(self) -> UserProfile:
        return UserProfile(
            id=self.id,
            email=self.email,
            native_language=self.native_language,
            onboarding_complete=self.onboarding_complete,
            is_premium=self.is_premium,
            created_at=self.created_at,
        )


class SqlUserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, user_id: uuid.UUID) -> UserProfile | None:
        row = await self._session.get(UserORM, user_id)
        return row.to_domain() if row else None

    async def upsert(
        self, *, user_id: uuid.UUID, email: str, native_language: str
    ) -> UserProfile:
        row = await self._session.get(UserORM, user_id)
        if row is None:
            row = UserORM(id=user_id, email=email.lower(), native_language=native_language)
            self._session.add(row)
        else:
            row.email = email.lower()
            row.native_language = native_language
        await self._session.flush()
        return row.to_domain()

    async def update_profile(
        self,
        user_id: uuid.UUID,
        *,
        native_language: str | None = None,
        onboarding_complete: bool | None = None,
    ) -> UserProfile:
        row = await self._session.get(UserORM, user_id)
        if row is None:
            raise NotFoundError("Profile not found.")
        if native_language is not None:
            row.native_language = native_language
        if onboarding_complete is not None:
            row.onboarding_complete = onboarding_complete
        await self._session.flush()
        return row.to_domain()
