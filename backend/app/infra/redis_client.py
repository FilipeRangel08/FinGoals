"""
🧠 Cliente Redis assíncrono — FinGoals
======================================
Usado para cache, blacklist de JWT (futuro) e health check.
"""

from redis.asyncio import Redis, from_url

from app.core.config import settings

# Cliente async criado no import (lazy: conecta na primeira operação).
redis_client: Redis = from_url(
    str(settings.REDIS_URL),
    encoding="utf-8",
    decode_responses=True,
)


async def check_redis() -> None:
    """Health check: faz PING no Redis. Levanta exceção se estiver fora."""
    await redis_client.ping()


async def close_redis() -> None:
    """Fecha a conexão com o Redis (shutdown da app / teardown de testes)."""
    await redis_client.aclose()
