"""
🧪 Configuração de testes — FinGoals
====================================
IMPORTANTE: as variáveis de ambiente são definidas ANTES de importar o app,
porque `app.core.config` cria o `settings` no import. Os valores apontam para
o Postgres/Redis do docker-compose (defaults de dev).
"""

import os

# --- Env de teste (precede qualquer import de app.*) -----------------------
_TEST_ENV = {
    "ENVIRONMENT": "development",
    "DATABASE_URL": "postgresql://fingoals:fingoals_dev_2026@localhost:5432/fingoals_db",
    "POSTGRES_USER": "fingoals",
    "POSTGRES_PASSWORD": "fingoals_dev_2026",
    "POSTGRES_DB": "fingoals_db",
    "REDIS_PASSWORD": "redis_dev_2026",
    "REDIS_URL": "redis://:redis_dev_2026@localhost:6379/0",
    "SECRET_KEY": "test-secret-key-com-no-minimo-32-caracteres-ok",
}
for _key, _value in _TEST_ENV.items():
    os.environ.setdefault(_key, _value)

import pytest_asyncio  # noqa: E402
from httpx import ASGITransport, AsyncClient  # noqa: E402


@pytest_asyncio.fixture(autouse=True)
async def _reset_resources():
    """
    Fecha o pool do engine e o Redis ao fim de CADA teste.

    Sem isso, o engine (singleton do módulo) mantém conexões asyncpg presas
    ao event loop de um teste; o teste seguinte (outro loop, em pytest-asyncio
    auto mode) reusaria uma conexão morta → 'Event loop is closed'.
    """
    yield
    from app.core.database import dispose_engine
    from app.infra.redis_client import close_redis

    await dispose_engine()
    await close_redis()


@pytest_asyncio.fixture
async def client() -> AsyncClient:
    """Cliente HTTP async ligado ao app ASGI."""
    from app.main import app

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as http_client:
        yield http_client
