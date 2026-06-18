"""HTTP routes for note-service."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from langnote_common import Page, PageParams
from langnote_common.errors import NotFoundError

from app.api.deps import NoteServiceDep
from app.core.security import CurrentClaims
from app.domain.models import Note
from app.schemas.note import CreateNoteRequest, NoteResponse, UpdateNoteRequest

router = APIRouter(prefix="/notes")

PageDep = Annotated[PageParams, Depends()]


def _resp(n: Note) -> NoteResponse:
    return NoteResponse(
        id=str(n.id),
        notebook_id=str(n.notebook_id),
        owner_id=str(n.owner_id),
        term=n.term,
        explanation=n.explanation,
        example=n.example,
        translation=n.translation,
        category=n.category,
        tags=n.tags,
        created_at=n.created_at,
        updated_at=n.updated_at,
    )


@router.post("", response_model=NoteResponse, status_code=status.HTTP_201_CREATED)
async def create_note(
    body: CreateNoteRequest, claims: CurrentClaims, service: NoteServiceDep
) -> NoteResponse:
    note = await service.create(
        claims.subject,
        notebook_id=body.notebook_id,
        term=body.term,
        explanation=body.explanation,
        example=body.example,
        translation=body.translation,
        category=body.category,
        tags=body.tags,
    )
    return _resp(note)


@router.get("", response_model=Page[NoteResponse])
async def search_notes(
    claims: CurrentClaims,
    service: NoteServiceDep,
    params: PageDep,
    notebook_id: Annotated[str | None, Query()] = None,
    q: Annotated[str | None, Query(description="Free-text search")] = None,
    tag: Annotated[str | None, Query()] = None,
    category: Annotated[str | None, Query()] = None,
) -> Page[NoteResponse]:
    page = await service.search(
        claims.subject,
        notebook_id=notebook_id,
        query=q,
        tag=tag,
        category=category,
        params=params,
    )
    return Page(
        items=[_resp(n) for n in page.items],
        total=page.total,
        limit=page.limit,
        offset=page.offset,
    )


@router.get("/{note_id}", response_model=NoteResponse)
async def get_note(
    note_id: str, claims: CurrentClaims, service: NoteServiceDep
) -> NoteResponse:
    note = await service.get(claims.subject, note_id)
    if note is None:
        raise NotFoundError("Note not found.")
    return _resp(note)


@router.patch("/{note_id}", response_model=NoteResponse)
async def update_note(
    note_id: str, body: UpdateNoteRequest, claims: CurrentClaims, service: NoteServiceDep
) -> NoteResponse:
    note = await service.update(
        claims.subject,
        note_id,
        term=body.term,
        explanation=body.explanation,
        example=body.example,
        translation=body.translation,
        category=body.category,
        tags=body.tags,
    )
    return _resp(note)


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_note(
    note_id: str, claims: CurrentClaims, service: NoteServiceDep
) -> None:
    await service.delete(claims.subject, note_id)
