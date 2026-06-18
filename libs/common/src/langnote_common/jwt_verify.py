"""Local access-token verification using auth-service's published public keys.

Downstream services do NOT hold the signing key. They fetch the JWKS document
(`/.well-known/jwks.json`) from auth-service once, cache it by `kid`, and verify
tokens offline. If a token references an unknown `kid`, the cache refreshes once
(handles key rotation) before giving up.

This module deliberately does no HTTP itself — the caller supplies a `fetch_jwks`
callable. That keeps `langnote_common` free of an HTTP client dependency and makes
the cache trivial to unit test.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Callable

import jwt
from jwt import PyJWK, PyJWKSet

from langnote_common.errors import UnauthorizedError

JWKSFetcher = Callable[[], dict[str, Any]]


@dataclass(frozen=True)
class TokenClaims:
    """The claims a downstream service cares about."""

    subject: str  # user id (the `sub` claim)
    premium: bool
    raw: dict[str, Any] = field(default_factory=dict)


class JWKSCache:
    """Caches the JWKS document and resolves a signing key by `kid`."""

    def __init__(self, fetch_jwks: JWKSFetcher, *, ttl_seconds: int = 600) -> None:
        self._fetch = fetch_jwks
        self._ttl = ttl_seconds
        self._jwks: PyJWKSet | None = None
        self._fetched_at: float = 0.0

    def _refresh(self) -> None:
        self._jwks = PyJWKSet.from_dict(self._fetch())
        self._fetched_at = time.monotonic()

    def _is_stale(self) -> bool:
        return self._jwks is None or (time.monotonic() - self._fetched_at) > self._ttl

    def get_key(self, kid: str) -> PyJWK:
        if self._is_stale():
            self._refresh()
        assert self._jwks is not None
        try:
            return self._jwks[kid]
        except KeyError:
            # Unknown kid: maybe a freshly rotated key. Force one refresh, then retry.
            self._refresh()
            try:
                return self._jwks[kid]
            except KeyError as exc:
                raise UnauthorizedError("Unknown signing key.") from exc


def verify_access_token(
    token: str,
    *,
    cache: JWKSCache,
    issuer: str,
    audience: str,
    algorithms: tuple[str, ...] = ("RS256",),
) -> TokenClaims:
    """Verify signature, expiry, issuer and audience; return the useful claims."""
    try:
        header = jwt.get_unverified_header(token)
    except jwt.PyJWTError as exc:
        raise UnauthorizedError("Malformed token.") from exc

    kid = header.get("kid")
    if not kid:
        raise UnauthorizedError("Token missing key id.")

    signing_key = cache.get_key(kid)

    try:
        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=list(algorithms),
            issuer=issuer,
            audience=audience,
            options={"require": ["exp", "sub", "iss", "aud"]},
        )
    except jwt.ExpiredSignatureError as exc:
        raise UnauthorizedError("Token has expired.") from exc
    except jwt.PyJWTError as exc:
        raise UnauthorizedError("Invalid token.") from exc

    return TokenClaims(
        subject=str(payload["sub"]),
        premium=bool(payload.get("premium", False)),
        raw=payload,
    )
