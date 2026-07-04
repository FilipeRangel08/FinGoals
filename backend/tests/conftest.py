"""
🧪 Configuração de testes — FinGoals
====================================
Usa um banco DEDICADO (`fingoals_test`) e o Redis DB 1, isolados do ambiente
de dev. O env é definido ANTES de importar app.* (o config cria `settings` no
import). O schema é criado via Base.metadata (sincronamente, sem event loop) e
cada teste roda com banco + Redis limpos.
"""

import os

_TEST_DB = "fingoals_test"
os.environ["DATABASE_URL"] = f"postgresql://fingoals:fingoals_dev_2026@localhost:5432/{_TEST_DB}"
os.environ.setdefault("POSTGRES_USER", "fingoals")
os.environ.setdefault("POSTGRES_PASSWORD", "fingoals_dev_2026")
os.environ.setdefault("POSTGRES_DB", _TEST_DB)
os.environ["REDIS_URL"] = "redis://:redis_dev_2026@localhost:6379/1"
os.environ.setdefault("REDIS_PASSWORD", "redis_dev_2026")
os.environ.setdefault("SECRET_KEY", "test-secret-key-com-no-minimo-32-caracteres-ok")

import psycopg  # noqa: E402
import pytest  # noqa: E402
import pytest_asyncio  # noqa: E402
import redis as sync_redis  # noqa: E402
from httpx import ASGITransport, AsyncClient  # noqa: E402
from sqlalchemy import create_engine, text  # noqa: E402

# Importa Base + models para registrar as tabelas em Base.metadata.
from app.core.base import Base  # noqa: E402
from app.modules.households import models as _households  # noqa: E402, F401
from app.modules.users import models as _users  # noqa: E402, F401

_SYNC_URL = f"postgresql+psycopg://fingoals:fingoals_dev_2026@localhost:5432/{_TEST_DB}"
_ADMIN_DSN = "host=localhost port=5432 user=fingoals password=fingoals_dev_2026 dbname=fingoals_db"


def _ensure_test_database() -> None:
    """Cria o banco de teste se não existir (conecta no banco de dev p/ isso)."""
    admin = psycopg.connect(_ADMIN_DSN, autocommit=True)
    try:
        with admin.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (_TEST_DB,))
            if cur.fetchone() is None:
                cur.execute(f'CREATE DATABASE "{_TEST_DB}"')
    finally:
        admin.close()


_ensure_test_database()
_sync_engine = create_engine(_SYNC_URL)
# Schema sempre em sincronia com os models (acompanha mudanças entre fases).
Base.metadata.drop_all(_sync_engine)
Base.metadata.create_all(_sync_engine)
_sync_redis = sync_redis.from_url("redis://:redis_dev_2026@localhost:6379/1")


@pytest.fixture(autouse=True)
def _clean_state():
    """Zera o banco e o Redis de teste antes de cada teste (isolamento)."""
    with _sync_engine.begin() as conn:
        conn.execute(
            text("TRUNCATE households, household_members, users RESTART IDENTITY CASCADE")
        )
    _sync_redis.flushdb()
    yield


@pytest_asyncio.fixture(autouse=True)
async def _reset_async_resources():
    """Fecha engine async + Redis async ao fim de cada teste (evita conexão asyncpg presa entre event loops)."""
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
