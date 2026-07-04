"""Endpoints de autenticação — /auth."""

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.modules.auth import service
from app.modules.auth.dependencies import CurrentUser
from app.modules.auth.schemas import (
    AuthResponse,
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenPair,
    UserRead,
)

router = APIRouter(prefix="/auth", tags=["auth"])

DbSession = Annotated[AsyncSession, Depends(get_db)]


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(data: RegisterRequest, db: DbSession) -> AuthResponse:
    user = await service.register(db, data)
    tokens = await service.issue_tokens(db, user)
    return AuthResponse(user=UserRead.model_validate(user), tokens=tokens)


@router.post("/login")
async def login(data: LoginRequest, db: DbSession) -> TokenPair:
    user = await service.authenticate(db, data.email, data.password)
    return await service.issue_tokens(db, user)


@router.post("/refresh")
async def refresh(data: RefreshRequest, db: DbSession) -> TokenPair:
    return await service.rotate_refresh(db, data.refresh_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(data: RefreshRequest) -> None:
    await service.revoke_refresh(data.refresh_token)


@router.get("/me")
async def me(user: CurrentUser) -> UserRead:
    return UserRead.model_validate(user)
