"""Configuration for auth-service, loaded from environment / .env."""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="AUTH_", extra="ignore")

    # Database
    database_url: str = Field(
        default="postgresql+asyncpg://langnote:langnote@localhost:5432/auth_db"
    )

    # Token lifetimes
    access_token_ttl_seconds: int = 900           # 15 minutes
    refresh_token_ttl_seconds: int = 60 * 60 * 24 * 14  # 14 days

    # JWT identity
    issuer: str = "langnote-auth"
    audience: str = "langnote"

    # Where the RSA keypair lives. If the private key file is absent, one is generated
    # on startup and written here (dev convenience; in prod you mount a real secret).
    private_key_path: str = "/keys/private.pem"
    public_key_path: str = "/keys/public.pem"
    key_id: str = "auth-key-1"

    # The user-service base URL, used to provision a profile after registration.
    user_service_url: str = "http://user-service:8002"

    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])


@lru_cache
def get_settings() -> Settings:
    return Settings()
