"""Application/use-case layer for notebook-service."""

from __future__ import annotations

import uuid

from langnote_common import Page, PageParams

from app.domain.models import Notebook, NotebookRepository


class NotebookService:
    def __init__(self, repo: NotebookRepository) -> None:
        self._repo = repo

    async def create(
        self, owner_id: str, *, title: str, target_language: str, description: str | None
    ) -> Notebook:
        return await self._repo.create(
            owner_id=uuid.UUID(owner_id),
            title=title,
            target_language=target_language,
            description=description,
        )

    async def get(self, owner_id: str, notebook_id: str) -> Notebook | None:
        return await self._repo.get_for_owner(
            uuid.UUID(notebook_id), uuid.UUID(owner_id)
        )

    async def list(self, owner_id: str, params: PageParams) -> Page[Notebook]:
        items, total = await self._repo.list_for_owner(
            uuid.UUID(owner_id), limit=params.limit, offset=params.offset
        )
        return Page.of(items, total, params)

    async def update(
        self, owner_id: str, notebook_id: str, *, title: str | None, description: str | None
    ) -> Notebook:
        return await self._repo.update(
            uuid.UUID(notebook_id), uuid.UUID(owner_id), title=title, description=description
        )

    async def delete(self, owner_id: str, notebook_id: str) -> None:
        await self._repo.delete(uuid.UUID(notebook_id), uuid.UUID(owner_id))
