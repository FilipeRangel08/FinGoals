"""
🔐 Segurança — hash de senha (Argon2id) e JWT (PyJWT).
======================================================
- Senhas: Argon2id via pwdlib (parâmetros seguros por padrão).
- Tokens: access (curto) e refresh (longo), ambos com `jti` para revogação.
"""

import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from pwdlib import PasswordHash

from app.core.config import settings

_password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Gera o hash Argon2id da senha."""
    return _password_hash.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Confere a senha contra o hash armazenado."""
    return _password_hash.verify(password, password_hash)


def _encode(subject: uuid.UUID, token_type: str, ttl: timedelta, extra: dict[str, Any] | None = None) -> tuple[str, str]:
    now = datetime.now(UTC)
    jti = uuid.uuid4().hex
    payload: dict[str, Any] = {
        "sub": str(subject),
        "type": token_type,
        "jti": jti,
        "iat": now,
        "exp": now + ttl,
    }
    if extra:
        payload.update(extra)
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return token, jti


def create_access_token(user_id: uuid.UUID, household_id: uuid.UUID | None) -> str:
    """Access token curto. Carrega `hid` como dica (autoridade vem do banco)."""
    extra = {"hid": str(household_id)} if household_id else {}
    token, _ = _encode(
        user_id, "access", timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES), extra
    )
    return token


def create_refresh_token(user_id: uuid.UUID) -> tuple[str, str]:
    """Refresh token longo. Retorna (token, jti) — o jti é rastreado no Redis."""
    return _encode(user_id, "refresh", timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS))


def decode_token(token: str) -> dict[str, Any]:
    """Decodifica e valida assinatura/expiração. Levanta jwt.InvalidTokenError se inválido."""
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
