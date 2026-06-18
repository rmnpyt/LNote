"""Application/use-case layer for note-service."""

from __future__ import annotations

import uuid

from langnote_common import Page, PageParams
from langnote_common.errors import NotFoundError

from app.domain.models import Note, NoteFilter, NoteRepository


class NoteService:
    def __init__(self, repo: NoteRepository) -> None:
        self._repo = repo

    async def create(
        self,
        owner_id: str,
        *,
        notebook_id: str,
        term: str,
        explanation: str | None,
        example: str | None,
        translation: str | None,
        category: str | None,
        tags: list[str],
    ) -> Note:
        note = Note(
            id=uuid.uuid4(),
            notebook_id=uuid.UUID(notebook_id),
            owner_id=uuid.UUID(owner_id),
            term=term,
            explanation=explanation,
            example=example,
            translation=translation,
            category=category,
            tags=_normalize_tags(tags),
        )
        return await self._repo.create(note)

    async def get(self, owner_id: str, note_id: str) -> Note | None:
        return await self._repo.get_for_owner(uuid.UUID(note_id), uuid.UUID(owner_id))

    async def search(
        self,
        owner_id: str,
        *,
        notebook_id: str | None,
        query: str | None,
        tag: str | None,
        category: str | None,
        params: PageParams,
    ) -> Page[Note]:
        flt = NoteFilter(
            notebook_id=uuid.UUID(notebook_id) if notebook_id else None,
            query=query,
            tag=tag,
            category=category,
        )
        items, total = await self._repo.search(
            uuid.UUID(owner_id), flt, limit=params.limit, offset=params.offset
        )
        return Page.of(items, total, params)

    async def update(
        self,
        owner_id: str,
        note_id: str,
        *,
        term: str | None,
        explanation: str | None,
        example: str | None,
        translation: str | None,
        category: str | None,
        tags: list[str] | None,
    ) -> Note:
        existing = await self._repo.get_for_owner(uuid.UUID(note_id), uuid.UUID(owner_id))
        if existing is None:
            raise NotFoundError("Note not found.")

        # Partial update: only overwrite provided fields.
        existing.term = term if term is not None else existing.term
        existing.explanation = explanation if explanation is not None else existing.explanation
        existing.example = example if example is not None else existing.example
        existing.translation = translation if translation is not None else existing.translation
        existing.category = category if category is not None else existing.category
        if tags is not None:
            existing.tags = _normalize_tags(tags)

        return await self._repo.update(existing)

    async def delete(self, owner_id: str, note_id: str) -> None:
        await self._repo.delete(uuid.UUID(note_id), uuid.UUID(owner_id))


def _normalize_tags(tags: list[str]) -> list[str]:
    """Lowercase, strip, dedupe while preserving order."""
    seen: set[str] = set()
    out: list[str] = []
    for raw in tags:
        t = raw.strip().lower()
        if t and t not in seen:
            seen.add(t)
            out.append(t)
    return out
