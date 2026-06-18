"""Dependency wiring for notebook-service."""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db import get_session
from app.infrastructure.models import SqlNotebookRepository
from app.services.notebook_service import NotebookService

SessionDep = Annotated[AsyncSession, Depends(get_session)]


def get_notebook_service(session: SessionDep) -> NotebookService:
    return NotebookService(SqlNotebookRepository(session))


NotebookServiceDep = Annotated[NotebookService, Depends(get_notebook_service)]
