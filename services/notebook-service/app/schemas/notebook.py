"""Pydantic v2 schemas for notebook-service."""

from __future__ import annotations

import datetime as dt

from pydantic import BaseModel, Field


class CreateNotebookRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    target_language: str = Field(min_length=2, max_length=10)
    description: str | None = Field(default=None, max_length=2000)


class UpdateNotebookRequest(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)


class NotebookResponse(BaseModel):
    id: str
    owner_id: str
    title: str
    target_language: str
    description: str | None
    created_at: dt.datetime
    updated_at: dt.datetime
