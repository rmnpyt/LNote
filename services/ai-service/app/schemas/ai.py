"""Pydantic v2 schemas for ai-service."""

from __future__ import annotations

from pydantic import BaseModel, Field


class ExplainRequest(BaseModel):
    term: str = Field(min_length=1, max_length=500)
    target_language: str = Field(min_length=2, max_length=10)
    native_language: str = Field(min_length=2, max_length=10)


class ExplainResponse(BaseModel):
    term: str
    explanation: str
    examples: list[str]


class RelatedRequest(BaseModel):
    term: str = Field(min_length=1, max_length=500)
    target_language: str = Field(min_length=2, max_length=10)


class RelatedResponse(BaseModel):
    term: str
    related: list[str]


class CategorizeRequest(BaseModel):
    term: str = Field(min_length=1, max_length=500)
    existing_categories: list[str] = Field(default_factory=list, max_length=100)


class CategorizeResponse(BaseModel):
    term: str
    categories: list[str]
