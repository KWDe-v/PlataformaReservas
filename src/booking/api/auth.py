"""Endpoints de autenticação."""
from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm

from booking.core.deps import AuthServiceDep, CurrentUser
from booking.schemas.auth import Token, UserCreate, UserRead

router = APIRouter(prefix="/auth", tags=["auth"])

LoginForm = Annotated[OAuth2PasswordRequestForm, Depends()]


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(data: UserCreate, service: AuthServiceDep) -> UserRead:
    """Registrar um novo usuário."""
    user = await service.register(data.email, data.password)
    return UserRead.model_validate(user)


@router.post("/token", response_model=Token)
async def login(form: LoginForm, service: AuthServiceDep) -> Token:
    """Autenticar (fluxo OAuth2 password) e emitir um token de acesso."""
    token = await service.login(form.username, form.password)
    return Token(access_token=token)


@router.get("/me", response_model=UserRead)
async def me(current_user: CurrentUser) -> UserRead:
    """Retornar o usuário autenticado."""
    return UserRead.model_validate(current_user)
