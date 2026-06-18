"""Application/use-case layer for auth-service.

This is where the business rules live. It depends only on the repository *interface*
and the KeyManager, never on FastAPI or SQLAlchemy directly.
"""

from __future__ import annotations

import uuid
from typing import Awaitable, Callable

from langnote_common.errors import UnauthorizedError, ValidationFailedError

from app.core.config import Settings
from app.core.security import KeyManager, hash_password, verify_password
from app.domain.models import CredentialRepository
from app.schemas.auth import TokenPair

# A callable the API layer injects to provision the user's profile in user-service.
# Kept as a callable so the service layer doesn't import an HTTP client.
ProvisionProfile = Callable[[str, str, str], Awaitable[None]]


class AuthService:
    def __init__(
        self,
        *,
        repo: CredentialRepository,
        keys: KeyManager,
        settings: Settings,
    ) -> None:
        self._repo = repo
        self._keys = keys
        self._settings = settings

    def _issue_pair(self, *, subject: str, premium: bool) -> TokenPair:
        access = self._keys.sign(
            {"sub": subject, "premium": premium},
            ttl_seconds=self._settings.access_token_ttl_seconds,
            token_type="access",
        )
        refresh = self._keys.sign(
            {"sub": subject},
            ttl_seconds=self._settings.refresh_token_ttl_seconds,
            token_type="refresh",
        )
        return TokenPair(access_token=access, refresh_token=refresh)

    async def register(
        self,
        *,
        email: str,
        password: str,
        native_language: str,
        provision_profile: ProvisionProfile,
    ) -> tuple[str, TokenPair]:
        if await self._repo.get_by_email(email):
            raise ValidationFailedError("An account with this email already exists.")

        cred = await self._repo.create(email=email, password_hash=hash_password(password))

        # Provision the profile in user-service. If this fails, the credential still
        # exists; user-service exposes an idempotent upsert so a retry on next login
        # reconciles. (A production system would use an outbox/event here — see ROADMAP.)
        await provision_profile(str(cred.id), email, native_language)

        return str(cred.id), self._issue_pair(subject=str(cred.id), premium=cred.is_premium)

    async def login(self, *, email: str, password: str) -> TokenPair:
        cred = await self._repo.get_by_email(email)
        if not cred or not verify_password(password, cred.password_hash):
            # Same error for both cases: don't leak which emails exist.
            raise UnauthorizedError("Invalid email or password.")
        return self._issue_pair(subject=str(cred.id), premium=cred.is_premium)

    async def refresh(self, *, refresh_token: str) -> TokenPair:
        try:
            payload = self._keys.decode_refresh(refresh_token)
        except Exception as exc:  # noqa: BLE001 — normalize to our error type
            raise UnauthorizedError("Invalid refresh token.") from exc

        if payload.get("typ") != "refresh":
            raise UnauthorizedError("Not a refresh token.")

        cred = await self._repo.get_by_id(uuid.UUID(payload["sub"]))
        if not cred:
            raise UnauthorizedError("Account no longer exists.")

        # Re-issue with the *current* premium flag so upgrades take effect on refresh.
        return self._issue_pair(subject=str(cred.id), premium=cred.is_premium)
