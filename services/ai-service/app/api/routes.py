"""HTTP routes for ai-service. All routes are premium-gated in the service layer."""

from __future__ import annotations

from fastapi import APIRouter

from app.api.deps import AIServiceDep
from app.core.security import CurrentClaims
from app.schemas.ai import (
    CategorizeRequest,
    CategorizeResponse,
    ExplainRequest,
    ExplainResponse,
    RelatedRequest,
    RelatedResponse,
)

router = APIRouter(prefix="/ai")


@router.post("/explain", response_model=ExplainResponse)
async def explain(
    body: ExplainRequest, claims: CurrentClaims, service: AIServiceDep
) -> ExplainResponse:
    result = await service.explain(
        is_premium=claims.premium,
        term=body.term,
        target_language=body.target_language,
        native_language=body.native_language,
    )
    return ExplainResponse(term=result.term, explanation=result.explanation, examples=result.examples)


@router.post("/related", response_model=RelatedResponse)
async def related(
    body: RelatedRequest, claims: CurrentClaims, service: AIServiceDep
) -> RelatedResponse:
    result = await service.related(
        is_premium=claims.premium, term=body.term, target_language=body.target_language
    )
    return RelatedResponse(term=result.term, related=result.related)


@router.post("/categorize", response_model=CategorizeResponse)
async def categorize(
    body: CategorizeRequest, claims: CurrentClaims, service: AIServiceDep
) -> CategorizeResponse:
    result = await service.categorize(
        is_premium=claims.premium, term=body.term, existing_categories=body.existing_categories
    )
    return CategorizeResponse(term=result.term, categories=result.categories)
