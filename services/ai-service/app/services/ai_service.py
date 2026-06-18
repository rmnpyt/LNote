"""Application/use-case layer for ai-service.

Premium gating lives here: every method checks the caller's premium flag (read from the
verified JWT) before touching the provider. Free users get a PremiumRequiredError.
"""

from __future__ import annotations

from langnote_common.errors import PremiumRequiredError

from app.domain.models import (
    AIProvider,
    CategorySuggestions,
    Explanation,
    RelatedExpressions,
)


class AIService:
    def __init__(self, provider: AIProvider) -> None:
        self._provider = provider

    @staticmethod
    def _require_premium(is_premium: bool) -> None:
        if not is_premium:
            raise PremiumRequiredError()

    async def explain(
        self, *, is_premium: bool, term: str, target_language: str, native_language: str
    ) -> Explanation:
        self._require_premium(is_premium)
        return await self._provider.explain(
            term=term, target_language=target_language, native_language=native_language
        )

    async def related(
        self, *, is_premium: bool, term: str, target_language: str
    ) -> RelatedExpressions:
        self._require_premium(is_premium)
        return await self._provider.related(term=term, target_language=target_language)

    async def categorize(
        self, *, is_premium: bool, term: str, existing_categories: list[str]
    ) -> CategorySuggestions:
        self._require_premium(is_premium)
        return await self._provider.categorize(
            term=term, existing_categories=existing_categories
        )
