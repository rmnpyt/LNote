"""Dependency wiring for note-service."""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db import get_session
from app.infrastructure.models import SqlNoteRepository
from app.services.note_service import NoteService

SessionDep = Annotated[AsyncSession, Depends(get_session)]


def get_note_service(session: SessionDep) -> NoteService:
    return NoteService(SqlNoteRepository(session))


NoteServiceDep = Annotated[NoteService, Depends(get_note_service)]
