"""Configuration for notebook-service."""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="NOTEBOOK_", extra="ignore")

    database_url: str = Field(
        default="postgresql+asyncpg://langnote:langnote@localhost:5432/notebook_db"
    )

    # Token verification (downstream service).
    auth_jwks_url: str = "http://auth-service:8001/.well-known/jwks.json"
    issuer: str = "langnote-auth"
    audience: str = "langnote"

    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])


@lru_cache
def get_settings() -> Settings:
    return Settings()
