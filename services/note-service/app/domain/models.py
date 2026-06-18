"""Domain layer for note-service."""

from __future__ import annotations

import datetime as dt
import uuid
from dataclasses import dataclass, field
from typing import Protocol


@dataclass
class Note:
    id: uuid.UUID
    notebook_id: uuid.UUID
    owner_id: uuid.UUID
    term: str               # the word or expression being learned
    explanation: str | None  # the user's own explanation / definition
    example: str | None      # example sentence
    translation: str | None  # translation into the native language
    category: str | None
    tags: list[str] = field(default_factory=list)
    created_at: dt.datetime = field(default_factory=lambda: dt.datetime.now(dt.timezone.utc))
    updated_at: dt.datetime = field(default_factory=lambda: dt.datetime.now(dt.timezone.utc))


@dataclass
class NoteFilter:
    notebook_id: uuid.UUID | None = None
    query: str | None = None        # free-text across term/explanation/example
    tag: str | None = None
    category: str | None = None


class NoteRepository(Protocol):
    async def create(self, note: Note) -> Note: ...

    async def get_for_owner(self, note_id: uuid.UUID, owner_id: uuid.UUID) -> Note | None: ...

    async def search(
        self, owner_id: uuid.UUID, flt: NoteFilter, *, limit: int, offset: int
    ) -> tuple[list[Note], int]: ...

    async def update(self, note: Note) -> Note: ...

    async def delete(self, note_id: uuid.UUID, owner_id: uuid.UUID) -> None: ...
