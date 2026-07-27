"""Schemas de autenticação e usuário."""
from __future__ import annotations

import re
from datetime import datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _validate_email(value: str) -> str:
    """Validate a minimal e-mail shape without external dependencies."""
    candidate = value.strip().lower()
    if not _EMAIL_RE.match(candidate):
        raise ValueError("e-mail inválido")
    return candidate


Email = Annotated[str, Field(max_length=320), AfterValidator(_validate_email)]


class UserCreate(BaseModel):
    """Dados para registrar um novo usuário."""

    email: Email
    password: str = Field(min_length=8, max_length=128)


class UserRead(BaseModel):
    """Representação pública de um usuário."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    is_active: bool
    created_at: datetime


class Token(BaseModel):
    """Token de acesso emitido no login."""

    access_token: str
    token_type: str = "bearer"
