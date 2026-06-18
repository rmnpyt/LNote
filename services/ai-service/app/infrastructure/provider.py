"""A deterministic stub AIProvider so the stack runs without external API keys.

Swap this out for a real model client by implementing the same methods and binding it
in app/api/deps.py. Keeping the provider behind the domain Protocol means none of the
routing, gating, or schema code changes when you do.
"""

from __future__ import annotations

from app.domain.models import (
    CategorySuggestions,
    Explanation,
    RelatedExpressions,
)


class StubAIProvider:
    async def explain(
        self, *, term: str, target_language: str, native_language: str
    ) -> Explanation:
        return Explanation(
            term=term,
            explanation=(
                f"[stub] '{term}' is an expression in {target_language}. "
                f"A real provider would explain it for a {native_language} speaker here."
            ),
            examples=[
                f"[stub] Example sentence using '{term}'.",
                f"[stub] Another example with '{term}'.",
            ],
        )

    async def related(self, *, term: str, target_language: str) -> RelatedExpressions:
        return RelatedExpressions(
            term=term,
            related=[f"{term} (synonym)", f"{term} (related)", f"{term} (idiom)"],
        )

    async def categorize(
        self, *, term: str, existing_categories: list[str]
    ) -> CategorySuggestions:
        suggestions = ["vocabulary", "expressions", "grammar"]
        # Prefer reusing the user's existing categories when sensible.
        merged = list(dict.fromkeys(existing_categories + suggestions))
        return CategorySuggestions(term=term, categories=merged[:5])
