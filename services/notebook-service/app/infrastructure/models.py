"""ORM model + repository for notebooks. Every query is scoped by owner_id."""

from __future__ import annotations

import datetime as dt
import uuid

from langnote_common.errors import NotFoundError
from sqlalchemy import DateTime, String, Text, func, select
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from app.domain.models import Notebook
from app.infrastructure.db import Base


class NotebookORM(Base):
    __tablename__ = "notebooks"

    id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    owner_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    target_language: Mapped[str] = mapped_column(String(10), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[dt.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    def to_domain(self) -> Notebook:
        return Notebook(
            id=self.id,
            owner_id=self.owner_id,
            title=self.title,
            target_language=self.target_language,
            description=self.description,
            created_at=self.created_at,
            updated_at=self.updated_at,
        )


class SqlNotebookRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(
        self, *, owner_id: uuid.UUID, title: str, target_language: str, description: str | None
    ) -> Notebook:
        row = NotebookORM(
            owner_id=owner_id,
            title=title,
            target_language=target_language,
            description=description,
        )
        self._session.add(row)
        await self._session.flush()
        return row.to_domain()

    async def get_for_owner(
        self, notebook_id: uuid.UUID, owner_id: uuid.UUID
    ) -> Notebook | None:
        row = await self._session.get(NotebookORM, notebook_id)
        if row is None or row.owner_id != owner_id:
            return None
        return row.to_domain()

    async def list_for_owner(
        self, owner_id: uuid.UUID, *, limit: int, offset: int
    ) -> tuple[list[Notebook], int]:
        base = select(NotebookORM).where(NotebookORM.owner_id == owner_id)
        total = await self._session.scalar(
            select(func.count()).select_from(base.subquery())
        )
        rows = await self._session.scalars(
            base.order_by(NotebookORM.created_at.desc()).limit(limit).offset(offset)
        )
        return [r.to_domain() for r in rows], int(total or 0)

    async def update(
        self,
        notebook_id: uuid.UUID,
        owner_id: uuid.UUID,
        *,
        title: str | None,
        description: str | None,
    ) -> Notebook:
        row = await self._session.get(NotebookORM, notebook_id)
        if row is None or row.owner_id != owner_id:
            raise NotFoundError("Notebook not found.")
        if title is not None:
            row.title = title
        if description is not None:
            row.description = description
        await self._session.flush()
        return row.to_domain()

    async def delete(self, notebook_id: uuid.UUID, owner_id: uuid.UUID) -> None:
        row = await self._session.get(NotebookORM, notebook_id)
        if row is None or row.owner_id != owner_id:
            raise NotFoundError("Notebook not found.")
        await self._session.delete(row)
