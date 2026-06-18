"""Domain layer for ai-service.

Defines the AIProvider port. The application service depends on this interface, not on
any specific model vendor. v1 ships a deterministic stub implementation so the whole
stack runs offline; a real provider (Anthropic, OpenAI, a local model, etc.) is a drop-in
replacement that satisfies the same Protocol.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass
class Explanation:
    term: str
    explanation: str
    examples: list[str]


@dataclass
class RelatedExpressions:
    term: str
    related: list[str]


@dataclass
class CategorySuggestions:
    term: str
    categories: list[str]


class AIProvider(Protocol):
    async def explain(self, *, term: str, target_language: str, native_language: str) -> Explanation: ...

    async def related(self, *, term: str, target_language: str) -> RelatedExpressions: ...

    async def categorize(self, *, term: str, existing_categories: list[str]) -> CategorySuggestions: ...
