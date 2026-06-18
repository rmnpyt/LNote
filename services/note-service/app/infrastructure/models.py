"""ORM model + repository for notes, with owner-scoped search and filtering."""

from __future__ import annotations

import datetime as dt
import uuid

from langnote_common.errors import NotFoundError
from sqlalchemy import DateTime, String, Text, func, or_, select
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from app.domain.models import Note, NoteFilter
from app.infrastructure.db import Base


class NoteORM(Base):
    __tablename__ = "notes"

    id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    notebook_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), index=True, nullable=False
    )
    owner_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), index=True, nullable=False
    )
    term: Mapped[str] = mapped_column(String(500), nullable=False)
    explanation: Mapped[str | None] = mapped_column(Text, nullable=True)
    example: Mapped[str | None] = mapped_column(Text, nullable=True)
    translation: Mapped[str | None] = mapped_column(Text, nullable=True)
    category: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    tags: Mapped[list[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    created_at: Mapped[dt.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[dt.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    def to_domain(self) -> Note:
        return Note(
            id=self.id,
            notebook_id=self.notebook_id,
            owner_id=self.owner_id,
            term=self.term,
            explanation=self.explanation,
            example=self.example,
            translation=self.translation,
            category=self.category,
            tags=list(self.tags or []),
            created_at=self.created_at,
            updated_at=self.updated_at,
        )


class SqlNoteRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, note: Note) -> Note:
        row = NoteORM(
            id=note.id,
            notebook_id=note.notebook_id,
            owner_id=note.owner_id,
            term=note.term,
            explanation=note.explanation,
            example=note.example,
            translation=note.translation,
            category=note.category,
            tags=note.tags,
        )
        self._session.add(row)
        await self._session.flush()
        return row.to_domain()

    async def get_for_owner(self, note_id: uuid.UUID, owner_id: uuid.UUID) -> Note | None:
        row = await self._session.get(NoteORM, note_id)
        if row is None or row.owner_id != owner_id:
            return None
        return row.to_domain()

    async def search(
        self, owner_id: uuid.UUID, flt: NoteFilter, *, limit: int, offset: int
    ) -> tuple[list[Note], int]:
        stmt = select(NoteORM).where(NoteORM.owner_id == owner_id)

        if flt.notebook_id is not None:
            stmt = stmt.where(NoteORM.notebook_id == flt.notebook_id)
        if flt.category is not None:
            stmt = stmt.where(NoteORM.category == flt.category)
        if flt.tag is not None:
            # ARRAY containment: notes whose tags include the requested tag.
            stmt = stmt.where(NoteORM.tags.any(flt.tag))
        if flt.query:
            pattern = f"%{flt.query}%"
            # v1 uses ILIKE for portability. ROADMAP: replace with a tsvector + GIN index
            # (per target language) for ranked full-text search.
            stmt = stmt.where(
                or_(
                    NoteORM.term.ilike(pattern),
                    NoteORM.explanation.ilike(pattern),
                    NoteORM.example.ilike(pattern),
                    NoteORM.translation.ilike(pattern),
                )
            )

        total = await self._session.scalar(select(func.count()).select_from(stmt.subquery()))
        rows = await self._session.scalars(
            stmt.order_by(NoteORM.created_at.desc()).limit(limit).offset(offset)
        )
        return [r.to_domain() for r in rows], int(total or 0)

    async def update(self, note: Note) -> Note:
        row = await self._session.get(NoteORM, note.id)
        if row is None or row.owner_id != note.owner_id:
            raise NotFoundError("Note not found.")
        row.term = note.term
        row.explanation = note.explanation
        row.example = note.example
        row.translation = note.translation
        row.category = note.category
        row.tags = note.tags
        await self._session.flush()
        return row.to_domain()

    async def delete(self, note_id: uuid.UUID, owner_id: uuid.UUID) -> None:
        row = await self._session.get(NoteORM, note_id)
        if row is None or row.owner_id != owner_id:
            raise NotFoundError("Note not found.")
        await self._session.delete(row)
