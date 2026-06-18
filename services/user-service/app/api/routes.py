"""HTTP routes for user-service."""

from __future__ import annotations

from fastapi import APIRouter
from langnote_common.errors import NotFoundError

from app.api.deps import UserServiceDep
from app.core.security import CurrentClaims
from app.schemas.user import InternalUpsertRequest, ProfileResponse, UpdateProfileRequest

router = APIRouter()


@router.get("/users/me", response_model=ProfileResponse)
async def get_me(claims: CurrentClaims, service: UserServiceDep) -> ProfileResponse:
    profile = await service.get_me(claims.subject)
    if profile is None:
        raise NotFoundError("Profile not found.")
    return _to_response(profile)


@router.patch("/users/me", response_model=ProfileResponse)
async def update_me(
    body: UpdateProfileRequest, claims: CurrentClaims, service: UserServiceDep
) -> ProfileResponse:
    profile = await service.update_profile(
        claims.subject,
        native_language=body.native_language,
        onboarding_complete=body.onboarding_complete,
    )
    return _to_response(profile)


internal_router = APIRouter()


@internal_router.put("/internal/users/{user_id}", response_model=ProfileResponse)
async def upsert_profile(
    user_id: str, body: InternalUpsertRequest, service: UserServiceDep
) -> ProfileResponse:
    """Idempotent profile provisioning. Called only by auth-service on the internal network.

    NOTE: v1 leaves this unauthenticated on the cluster-internal network. ROADMAP covers
    locking it down with a service-to-service token or network policy.
    """
    profile = await service.upsert(
        user_id, email=body.email, native_language=body.native_language
    )
    return _to_response(profile)


def _to_response(profile) -> ProfileResponse:
    return ProfileResponse(
        id=str(profile.id),
        email=profile.email,
        native_language=profile.native_language,
        onboarding_complete=profile.onboarding_complete,
        is_premium=profile.is_premium,
        created_at=profile.created_at,
    )
