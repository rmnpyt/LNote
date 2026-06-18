"""Configuration for ai-service (stateless; verifies tokens, calls an AI provider)."""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="AI_", extra="ignore")

    # Token verification (downstream service).
    auth_jwks_url: str = "http://auth-service:8001/.well-known/jwks.json"
    issuer: str = "langnote-auth"
    audience: str = "langnote"

    # note-service base URL, used to read the user's existing categories for suggestions.
    note_service_url: str = "http://note-service:8004"

    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])


@lru_cache
def get_settings() -> Settings:
    return Settings()
