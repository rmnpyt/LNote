"""HTTP routes for auth-service. Thin: parse, delegate to AuthService, return."""

from __future__ import annotations

from fastapi import APIRouter, status

from app.api.deps import AuthServiceDep, KeysDep, SettingsDep, make_provision_profile
from app.schemas.auth import (
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    RegisterResponse,
    TokenPair,
)

router = APIRouter()


@router.post("/auth/register", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED)
async def register(
    body: RegisterRequest, service: AuthServiceDep, settings: SettingsDep
) -> RegisterResponse:
    user_id, tokens = await service.register(
        email=body.email,
        password=body.password,
        native_language=body.native_language,
        provision_profile=make_provision_profile(settings),
    )
    return RegisterResponse(id=user_id, email=body.email, tokens=tokens)


@router.post("/auth/login", response_model=TokenPair)
async def login(body: LoginRequest, service: AuthServiceDep) -> TokenPair:
    return await service.login(email=body.email, password=body.password)


@router.post("/auth/refresh", response_model=TokenPair)
async def refresh(body: RefreshRequest, service: AuthServiceDep) -> TokenPair:
    return await service.refresh(refresh_token=body.refresh_token)


jwks_router = APIRouter()


@jwks_router.get("/.well-known/jwks.json")
async def jwks(keys: KeysDep) -> dict:
    """Public keys for downstream services to verify access tokens."""
    return keys.jwks()
