"""
Regras de negócio da autenticação.

- register: cria User + Household + HouseholdMember(owner) na MESMA transação.
- login: valida credenciais.
- tokens: emite par access/refresh; o refresh é rastreado no Redis (rotação
  single-use + revogação).
"""

import uuid

import jwt
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.infra.redis_client import redis_client
from app.modules.auth.schemas import RegisterRequest, TokenPair
from app.modules.households.models import Household, HouseholdMember
from app.modules.users.models import User
from app.shared.exceptions import EmailAlreadyExistsError, InvalidCredentialsError

_REFRESH_TTL_SECONDS = settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60

# Hash dummy para verificação em tempo constante quando o email não existe,
# evitando enumeração de usuário por timing no login.
_DUMMY_PASSWORD_HASH = hash_password("constant-time-dummy-password")


def _refresh_key(jti: str) -> str:
    return f"refresh:{jti}"


async def get_active_household_id(db: AsyncSession, user_id: uuid.UUID) -> uuid.UUID | None:
    # order_by torna a escolha determinística caso exista >1 membership ativo
    # (defesa em profundidade; o índice único parcial garante no máximo 1).
    return await db.scalar(
        select(HouseholdMember.household_id)
        .where(
            HouseholdMember.user_id == user_id,
            HouseholdMember.status == "active",
        )
        .order_by(HouseholdMember.created_at)
    )


async def register(db: AsyncSession, data: RegisterRequest) -> User:
    """Cria o usuário e o household dele numa única transação atômica."""
    # Pré-checagem (caminho rápido). A autoridade real de unicidade é a
    # constraint UNIQUE do banco, tratada no except abaixo (corrida concorrente).
    existing = await db.scalar(select(User.id).where(User.email == data.email))
    if existing is not None:
        raise EmailAlreadyExistsError("Email já cadastrado.")

    user = User(name=data.name, email=data.email, password_hash=hash_password(data.password))
    db.add(user)
    try:
        await db.flush()
        household = Household(name=f"Casa de {data.name}", created_by=user.id)
        db.add(household)
        await db.flush()
        db.add(
            HouseholdMember(
                household_id=household.id, user_id=user.id, role="owner", status="active"
            )
        )
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise EmailAlreadyExistsError("Email já cadastrado.") from exc

    await db.refresh(user)
    return user


async def authenticate(db: AsyncSession, email: str, password: str) -> User:
    user = await db.scalar(select(User).where(User.email == email))
    if user is None:
        # Verificação dummy para o tempo de resposta não revelar se o email existe.
        verify_password(password, _DUMMY_PASSWORD_HASH)
        raise InvalidCredentialsError("Email ou senha inválidos.")
    if not verify_password(password, user.password_hash):
        raise InvalidCredentialsError("Email ou senha inválidos.")
    return user


async def issue_tokens(db: AsyncSession, user: User) -> TokenPair:
    household_id = await get_active_household_id(db, user.id)
    access = create_access_token(user.id, household_id)
    refresh, jti = create_refresh_token(user.id)
    await redis_client.set(_refresh_key(jti), str(user.id), ex=_REFRESH_TTL_SECONDS)
    return TokenPair(access_token=access, refresh_token=refresh)


async def rotate_refresh(db: AsyncSession, refresh_token: str) -> TokenPair:
    """Valida o refresh, invalida-o (single-use atômico) e emite um novo par."""
    try:
        payload = decode_token(refresh_token)
    except jwt.InvalidTokenError as exc:
        raise InvalidCredentialsError("Refresh token inválido.") from exc

    if payload.get("type") != "refresh":
        raise InvalidCredentialsError("Token não é um refresh token.")

    # Valida o formato ANTES de consumir o token (não gasta o jti num erro).
    try:
        user_id = uuid.UUID(payload["sub"])
    except (KeyError, ValueError) as exc:
        raise InvalidCredentialsError("Refresh token malformado.") from exc

    # getdel: checa existência e invalida num único round-trip atômico
    # (single-use à prova de corrida — elimina o TOCTOU do get+delete).
    if await redis_client.getdel(_refresh_key(payload.get("jti", ""))) is None:
        raise InvalidCredentialsError("Refresh token expirado ou já utilizado.")

    user = await db.get(User, user_id)
    if user is None:
        raise InvalidCredentialsError("Usuário não encontrado.")
    return await issue_tokens(db, user)


async def revoke_refresh(refresh_token: str) -> None:
    """Logout: invalida o refresh token (se ainda decodificável)."""
    try:
        payload = decode_token(refresh_token)
    except jwt.InvalidTokenError:  # token já inválido: nada a revogar
        return
    if payload.get("type") == "refresh" and payload.get("jti"):
        await redis_client.delete(_refresh_key(payload["jti"]))
