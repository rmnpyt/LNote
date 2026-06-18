"""Pydantic v2 schemas for note-service."""

from __future__ import annotations

import datetime as dt

from pydantic import BaseModel, Field


class CreateNoteRequest(BaseModel):
    notebook_id: str
    term: str = Field(min_length=1, max_length=500)
    explanation: str | None = Field(default=None, max_length=5000)
    example: str | None = Field(default=None, max_length=5000)
    translation: str | None = Field(default=None, max_length=5000)
    category: str | None = Field(default=None, max_length=100)
    tags: list[str] = Field(default_factory=list, max_length=50)


class UpdateNoteRequest(BaseModel):
    term: str | None = Field(default=None, min_length=1, max_length=500)
    explanation: str | None = Field(default=None, max_length=5000)
    example: str | None = Field(default=None, max_length=5000)
    translation: str | None = Field(default=None, max_length=5000)
    category: str | None = Field(default=None, max_length=100)
    tags: list[str] | None = Field(default=None, max_length=50)


class NoteResponse(BaseModel):
    id: str
    notebook_id: str
    owner_id: str
    term: str
    explanation: str | None
    example: str | None
    translation: str | None
    category: str | None
    tags: list[str]
    created_at: dt.datetime
    updated_at: dt.datetime
