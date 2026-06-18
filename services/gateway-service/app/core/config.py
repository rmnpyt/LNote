"""Gateway service configuration."""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Upstream service base URLs (no trailing slash)
    auth_service_url: str = "http://localhost:8001"
    user_service_url: str = "http://localhost:8002"
    notebook_service_url: str = "http://localhost:8003"
    note_service_url: str = "http://localhost:8004"
    ai_service_url: str = "http://localhost:8005"

    # CORS — comma-separated origins allowed to talk to the gateway
    cors_origins: list[str] = ["http://localhost:3000"]

    # Proxy behaviour
    # Maximum time (seconds) to wait for an upstream response
    upstream_timeout: float = 30.0

    model_config = {"env_prefix": "GATEWAY_", "env_file": ".env", "extra": "ignore"}


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
