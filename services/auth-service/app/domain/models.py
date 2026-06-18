"""Domain layer for auth-service: the entity and the repository contract.

No SQLAlchemy, no FastAPI here — only the shape of the data and what the service
layer is allowed to ask of storage. The infrastructure layer implements `CredentialRepository`.
"""

from __future__ import annotations

import datetime as dt
import uuid
from dataclasses import dataclass
from typing import Protocol


@dataclass
class Credential:
    """A user's authentication record. Profile data lives in user-service."""

    id: uuid.UUID
    email: str
    password_hash: str
    is_premium: bool
    created_at: dt.datetime


class CredentialRepository(Protocol):
    async def get_by_email(self, email: str) -> Credential | None: ...

    async def get_by_id(self, credential_id: uuid.UUID) -> Credential | None: ...

    async def create(self, *, email: str, password_hash: str) -> Credential: ...

    async def set_premium(self, credential_id: uuid.UUID, premium: bool) -> None: ...
