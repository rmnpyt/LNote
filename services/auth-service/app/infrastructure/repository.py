"""ORM model + repository implementation for auth credentials."""

from __future__ import annotations

import datetime as dt
import uuid

from sqlalchemy import Boolean, DateTime, String, func, select
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from app.domain.models import Credential
from app.infrastructure.db import Base


class CredentialORM(Base):
    __tablename__ = "credentials"

    id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    is_premium: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[dt.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    def to_domain(self) -> Credential:
        return Credential(
            id=self.id,
            email=self.email,
            password_hash=self.password_hash,
            is_premium=self.is_premium,
            created_at=self.created_at,
        )


class SqlCredentialRepository:
    """Concrete `CredentialRepository` backed by SQLAlchemy."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_email(self, email: str) -> Credential | None:
        row = await self._session.scalar(
            select(CredentialORM).where(CredentialORM.email == email.lower())
        )
        return row.to_domain() if row else None

    async def get_by_id(self, credential_id: uuid.UUID) -> Credential | None:
        row = await self._session.get(CredentialORM, credential_id)
        return row.to_domain() if row else None

    async def create(self, *, email: str, password_hash: str) -> Credential:
        row = CredentialORM(email=email.lower(), password_hash=password_hash)
        self._session.add(row)
        await self._session.flush()
        return row.to_domain()

    async def set_premium(self, credential_id: uuid.UUID, premium: bool) -> None:
        row = await self._session.get(CredentialORM, credential_id)
        if row:
            row.is_premium = premium
            await self._session.flush()
