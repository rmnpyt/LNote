"""Pydantic v2 schemas for user-service."""

from __future__ import annotations

import datetime as dt

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    email: EmailStr
    native_language: str
    onboarding_complete: bool
    is_premium: bool
    created_at: dt.datetime


class UpdateProfileRequest(BaseModel):
    native_language: str | None = Field(default=None, min_length=2, max_length=10)
    onboarding_complete: bool | None = None


class InternalUpsertRequest(BaseModel):
    """Called by auth-service after registration. Not exposed to end users."""

    email: EmailStr
    native_language: str = Field(min_length=2, max_length=10)
