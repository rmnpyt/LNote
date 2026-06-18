"""Domain layer for notebook-service."""

from __future__ import annotations

import datetime as dt
import uuid
from dataclasses import dataclass
from typing import Protocol


@dataclass
class Notebook:
    id: uuid.UUID
    owner_id: uuid.UUID
    title: str
    target_language: str
    description: str | None
    created_at: dt.datetime
    updated_at: dt.datetime


class NotebookRepository(Protocol):
    async def create(
        self, *, owner_id: uuid.UUID, title: str, target_language: str, description: str | None
    ) -> Notebook: ...

    async def get_for_owner(
        self, notebook_id: uuid.UUID, owner_id: uuid.UUID
    ) -> Notebook | None: ...

    async def list_for_owner(
        self, owner_id: uuid.UUID, *, limit: int, offset: int
    ) -> tuple[list[Notebook], int]: ...

    async def update(
        self,
        notebook_id: uuid.UUID,
        owner_id: uuid.UUID,
        *,
        title: str | None,
        description: str | None,
    ) -> Notebook: ...

    async def delete(self, notebook_id: uuid.UUID, owner_id: uuid.UUID) -> None: ...
