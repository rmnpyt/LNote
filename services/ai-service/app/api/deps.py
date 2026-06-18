"""Dependency wiring for ai-service."""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends

from app.infrastructure.provider import StubAIProvider
from app.services.ai_service import AIService


def get_ai_service() -> AIService:
    # Swap StubAIProvider for a real provider here when ready.
    return AIService(StubAIProvider())


AIServiceDep = Annotated[AIService, Depends(get_ai_service)]
