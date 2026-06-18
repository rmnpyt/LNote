"""HTTP routes for notebook-service."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status
from langnote_common import Page, PageParams
from langnote_common.errors import NotFoundError

from app.api.deps import NotebookServiceDep
from app.core.security import CurrentClaims
from app.domain.models import Notebook
from app.schemas.notebook import (
    CreateNotebookRequest,
    NotebookResponse,
    UpdateNotebookRequest,
)

router = APIRouter(prefix="/notebooks")

PageDep = Annotated[PageParams, Depends()]


def _resp(n: Notebook) -> NotebookResponse:
    return NotebookResponse(
        id=str(n.id),
        owner_id=str(n.owner_id),
        title=n.title,
        target_language=n.target_language,
        description=n.description,
        created_at=n.created_at,
        updated_at=n.updated_at,
    )


@router.post("", response_model=NotebookResponse, status_code=status.HTTP_201_CREATED)
async def create_notebook(
    body: CreateNotebookRequest, claims: CurrentClaims, service: NotebookServiceDep
) -> NotebookResponse:
    nb = await service.create(
        claims.subject,
        title=body.title,
        target_language=body.target_language,
        description=body.description,
    )
    return _resp(nb)


@router.get("", response_model=Page[NotebookResponse])
async def list_notebooks(
    claims: CurrentClaims, service: NotebookServiceDep, params: PageDep
) -> Page[NotebookResponse]:
    page = await service.list(claims.subject, params)
    return Page(
        items=[_resp(n) for n in page.items],
        total=page.total,
        limit=page.limit,
        offset=page.offset,
    )


@router.get("/{notebook_id}", response_model=NotebookResponse)
async def get_notebook(
    notebook_id: str, claims: CurrentClaims, service: NotebookServiceDep
) -> NotebookResponse:
    nb = await service.get(claims.subject, notebook_id)
    if nb is None:
        raise NotFoundError("Notebook not found.")
    return _resp(nb)


@router.patch("/{notebook_id}", response_model=NotebookResponse)
async def update_notebook(
    notebook_id: str,
    body: UpdateNotebookRequest,
    claims: CurrentClaims,
    service: NotebookServiceDep,
) -> NotebookResponse:
    nb = await service.update(
        claims.subject, notebook_id, title=body.title, description=body.description
    )
    return _resp(nb)


@router.delete("/{notebook_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_notebook(
    notebook_id: str, claims: CurrentClaims, service: NotebookServiceDep
) -> None:
    await service.delete(claims.subject, notebook_id)
