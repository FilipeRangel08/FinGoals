"""
Dependencies de autenticação/autorização.

`get_current_user`  — resolve o usuário a partir do access token.
`get_current_household` — resolve o household ATIVO do usuário consultando o
banco (fonte de verdade), NÃO o claim do token. É o ponto onde o isolamento
multi-tenant é garantido: cada usuário só enxerga o próprio household.
"""

import uuid
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import decode_token
from app.modules.households.models import Household, HouseholdMember
from app.modules.users.models import User
from app.shared.exceptions import NoActiveHouseholdError

_bearer = HTTPBearer(auto_error=True)

_CREDENTIALS_EXC = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Credenciais inválidas.",
    headers={"WWW-Authenticate": "Bearer"},
)


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(_bearer)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    try:
        payload = decode_token(credentials.credentials)
    except jwt.InvalidTokenError as exc:
        raise _CREDENTIALS_EXC from exc

    if payload.get("type") != "access":
        raise _CREDENTIALS_EXC

    try:
        user_id = uuid.UUID(payload["sub"])
    except (KeyError, ValueError) as exc:
        raise _CREDENTIALS_EXC from exc

    user = await db.get(User, user_id)
    if user is None:
        raise _CREDENTIALS_EXC
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


async def get_current_household(
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Household:
    """Household ativo do usuário — validado no banco, nunca via claim do token."""
    household = await db.scalar(
        select(Household)
        .join(HouseholdMember, HouseholdMember.household_id == Household.id)
        .where(
            HouseholdMember.user_id == user.id,
            HouseholdMember.status == "active",
        )
        .order_by(HouseholdMember.created_at)  # determinístico se houver >1 ativo
    )
    if household is None:
        raise NoActiveHouseholdError("Usuário sem household ativo.")
    return household


CurrentHousehold = Annotated[Household, Depends(get_current_household)]
