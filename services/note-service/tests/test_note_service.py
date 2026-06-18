"""Tests for note-service search/filter logic using an in-memory fake repository.

Using a fake repo (instead of SQLite) keeps the test focused on the service-layer
behaviour — tag normalization, partial updates, owner scoping — independent of SQL.
"""

from __future__ import annotations

import uuid

import pytest
from langnote_common import PageParams
from langnote_common.errors import NotFoundError

from app.domain.models import Note, NoteFilter
from app.services.note_service import NoteService


class FakeRepo:
    def __init__(self) -> None:
        self._notes: dict[uuid.UUID, Note] = {}

    async def create(self, note: Note) -> Note:
        self._notes[note.id] = note
        return note

    async def get_for_owner(self, note_id, owner_id):
        n = self._notes.get(note_id)
        return n if n and n.owner_id == owner_id else None

    async def search(self, owner_id, flt: NoteFilter, *, limit, offset):
        items = [n for n in self._notes.values() if n.owner_id == owner_id]
        if flt.notebook_id:
            items = [n for n in items if n.notebook_id == flt.notebook_id]
        if flt.category:
            items = [n for n in items if n.category == flt.category]
        if flt.tag:
            items = [n for n in items if flt.tag in n.tags]
        if flt.query:
            q = flt.query.lower()
            items = [
                n
                for n in items
                if q in n.term.lower() or (n.explanation and q in n.explanation.lower())
            ]
        total = len(items)
        return items[offset : offset + limit], total

    async def update(self, note: Note) -> Note:
        self._notes[note.id] = note
        return note

    async def delete(self, note_id, owner_id):
        self._notes.pop(note_id, None)


@pytest.fixture
def service() -> NoteService:
    return NoteService(FakeRepo())


OWNER = str(uuid.uuid4())
NOTEBOOK = str(uuid.uuid4())


@pytest.mark.asyncio
async def test_create_normalizes_tags(service: NoteService):
    note = await service.create(
        OWNER,
        notebook_id=NOTEBOOK,
        term="bonjour",
        explanation="hello",
        example=None,
        translation="hello",
        category="greetings",
        tags=["  Greeting ", "greeting", "FORMAL"],
    )
    # lowercased, trimmed, deduped, order-preserving
    assert note.tags == ["greeting", "formal"]


@pytest.mark.asyncio
async def test_search_by_query_and_tag(service: NoteService):
    await service.create(
        OWNER, notebook_id=NOTEBOOK, term="bonjour", explanation="hello",
        example=None, translation=None, category=None, tags=["greeting"],
    )
    await service.create(
        OWNER, notebook_id=NOTEBOOK, term="merci", explanation="thank you",
        example=None, translation=None, category=None, tags=["politeness"],
    )

    by_query = await service.search(
        OWNER, notebook_id=None, query="hello", tag=None, category=None, params=PageParams()
    )
    assert by_query.total == 1
    assert by_query.items[0].term == "bonjour"

    by_tag = await service.search(
        OWNER, notebook_id=None, query=None, tag="politeness", category=None, params=PageParams()
    )
    assert by_tag.total == 1
    assert by_tag.items[0].term == "merci"


@pytest.mark.asyncio
async def test_update_missing_note_raises(service: NoteService):
    with pytest.raises(NotFoundError):
        await service.update(
            OWNER, str(uuid.uuid4()), term="x", explanation=None, example=None,
            translation=None, category=None, tags=None,
        )
