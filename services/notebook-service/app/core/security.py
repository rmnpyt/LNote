"""Access-token verification for a downstream service.

Holds a process-wide JWKS cache that fetches auth-service's public keys via httpx
and verifies tokens locally with langnote_common.
"""

from __future__ import annotations

from typing import Annotated

import httpx
from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from langnote_common import JWKSCache, TokenClaims, verify_access_token

from app.core.config import Settings, get_settings

_bearer = HTTPBearer(auto_error=True)


def build_jwks_cache(settings: Settings) -> JWKSCache:
    def _fetch() -> dict:
        resp = httpx.get(settings.auth_jwks_url, timeout=5.0)
        resp.raise_for_status()
        return resp.json()

    return JWKSCache(_fetch)


def get_current_claims(
    request: Request,
    creds: Annotated[HTTPAuthorizationCredentials, Depends(_bearer)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> TokenClaims:
    cache: JWKSCache = request.app.state.jwks_cache
    return verify_access_token(
        creds.credentials,
        cache=cache,
        issuer=settings.issuer,
        audience=settings.audience,
    )


CurrentClaims = Annotated[TokenClaims, Depends(get_current_claims)]
