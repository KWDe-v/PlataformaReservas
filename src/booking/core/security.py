"""Segurança: hashing de senhas (PBKDF2) e tokens JWT.

O hashing usa apenas a biblioteca padrão (``hashlib.pbkdf2_hmac``), evitando
dependências binárias e mantendo o formato compatível entre plataformas. Os
tokens JWT são assinados com PyJWT usando o segredo configurado.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
from datetime import UTC, datetime, timedelta

import jwt

from booking.config import get_settings
from booking.core.exceptions import AuthenticationError

_PBKDF2_ALGORITHM = "sha256"
_PBKDF2_ITERATIONS = 260_000
_SALT_BYTES = 16
_HASH_PREFIX = "pbkdf2_sha256"


def hash_password(password: str) -> str:
    """Return a salted PBKDF2 hash encoded as ``prefix$iters$salt$hash``."""
    if not password:
        raise ValueError("password must not be empty")
    salt = secrets.token_hex(_SALT_BYTES)
    digest = hashlib.pbkdf2_hmac(
        _PBKDF2_ALGORITHM, password.encode("utf-8"), salt.encode("ascii"), _PBKDF2_ITERATIONS
    )
    return f"{_HASH_PREFIX}${_PBKDF2_ITERATIONS}${salt}${digest.hex()}"


def verify_password(password: str, encoded: str) -> bool:
    """Verify ``password`` against a previously stored PBKDF2 hash."""
    try:
        prefix, iterations, salt, expected = encoded.split("$")
    except ValueError:
        return False
    if prefix != _HASH_PREFIX:
        return False
    digest = hashlib.pbkdf2_hmac(
        _PBKDF2_ALGORITHM, password.encode("utf-8"), salt.encode("ascii"), int(iterations)
    )
    return hmac.compare_digest(digest.hex(), expected)


def create_access_token(subject: str, *, ttl_seconds: int | None = None) -> str:
    """Create a signed JWT whose ``sub`` claim is ``subject``."""
    settings = get_settings()
    ttl = settings.access_token_ttl_seconds if ttl_seconds is None else ttl_seconds
    now = datetime.now(UTC)
    payload = {
        "sub": subject,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(seconds=ttl)).timestamp()),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> str:
    """Decode a JWT and return its ``sub`` claim, or raise on failure."""
    settings = get_settings()
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    except jwt.PyJWTError as exc:
        raise AuthenticationError("token inválido ou expirado") from exc
    subject = payload.get("sub")
    if not isinstance(subject, str):
        raise AuthenticationError("token sem identificador de usuário")
    return subject
