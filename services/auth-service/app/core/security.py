"""Cryptographic primitives for auth-service: password hashing, key loading, token signing.

auth-service is the *only* service that holds the RSA private key. It signs access and
refresh tokens with RS256 and publishes the matching public key as a JWKS document so
other services can verify offline.
"""

from __future__ import annotations

import datetime as dt
import os
import uuid
from pathlib import Path

import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from jwt.algorithms import RSAAlgorithm
from passlib.context import CryptContext

from app.core.config import Settings

_pwd = CryptContext(schemes=["argon2"], deprecated="auto")


def hash_password(plain: str) -> str:
    return _pwd.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    return _pwd.verify(plain, hashed)


class KeyManager:
    """Loads (or generates) the RSA keypair and exposes signing + JWKS."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._private_pem, self._public_pem = self._load_or_create()

    def _load_or_create(self) -> tuple[bytes, bytes]:
        priv_path = Path(self._settings.private_key_path)
        pub_path = Path(self._settings.public_key_path)

        if priv_path.exists() and pub_path.exists():
            return priv_path.read_bytes(), pub_path.read_bytes()

        # Dev convenience: generate a keypair and persist it. In production these files
        # are mounted from a secret and this branch never runs.
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        private_pem = key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption(),
        )
        public_pem = key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )
        priv_path.parent.mkdir(parents=True, exist_ok=True)
        priv_path.write_bytes(private_pem)
        os.chmod(priv_path, 0o600)
        pub_path.write_bytes(public_pem)
        return private_pem, public_pem

    @property
    def kid(self) -> str:
        return self._settings.key_id

    def sign(self, claims: dict, *, ttl_seconds: int, token_type: str) -> str:
        now = dt.datetime.now(tz=dt.timezone.utc)
        payload = {
            **claims,
            "iss": self._settings.issuer,
            "aud": self._settings.audience,
            "iat": now,
            "exp": now + dt.timedelta(seconds=ttl_seconds),
            "jti": str(uuid.uuid4()),
            "typ": token_type,
        }
        return jwt.encode(
            payload,
            self._private_pem,
            algorithm="RS256",
            headers={"kid": self.kid},
        )

    def decode_refresh(self, token: str) -> dict:
        """Verify a refresh token we issued (uses our own public key)."""
        return jwt.decode(
            token,
            self._public_pem,
            algorithms=["RS256"],
            issuer=self._settings.issuer,
            audience=self._settings.audience,
            options={"require": ["exp", "sub", "iss", "aud"]},
        )

    def jwks(self) -> dict:
        """Public key as a JWKS document for downstream verification."""
        jwk = RSAAlgorithm.to_jwk(
            serialization.load_pem_public_key(self._public_pem), as_dict=True
        )
        jwk.update({"kid": self.kid, "use": "sig", "alg": "RS256"})
        return {"keys": [jwk]}
