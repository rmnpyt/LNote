"""Tests for ai-service premium gating, exercised at the service layer.

We test the gating logic directly rather than via HTTP, since the HTTP layer's only
extra job is extracting `claims.premium` from a verified token (covered by auth-service
tests + langnote_common's verifier).
"""

from __future__ import annotations

import pytest
from langnote_common.errors import PremiumRequiredError

from app.infrastructure.provider import StubAIProvider
from app.services.ai_service import AIService


@pytest.fixture
def service() -> AIService:
    return AIService(StubAIProvider())


@pytest.mark.asyncio
async def test_free_user_is_blocked(service: AIService):
    with pytest.raises(PremiumRequiredError):
        await service.explain(
            is_premium=False, term="hola", target_language="es", native_language="en"
        )
    with pytest.raises(PremiumRequiredError):
        await service.related(is_premium=False, term="hola", target_language="es")
    with pytest.raises(PremiumRequiredError):
        await service.categorize(is_premium=False, term="hola", existing_categories=[])


@pytest.mark.asyncio
async def test_premium_user_gets_results(service: AIService):
    explanation = await service.explain(
        is_premium=True, term="hola", target_language="es", native_language="en"
    )
    assert explanation.term == "hola"
    assert explanation.examples

    related = await service.related(is_premium=True, term="hola", target_language="es")
    assert related.related

    cats = await service.categorize(
        is_premium=True, term="hola", existing_categories=["greetings"]
    )
    assert "greetings" in cats.categories
