"""
🗄️ Conexão assíncrona com o PostgreSQL — FinGoals
==================================================
Engine + session factory async (asyncpg) e helpers de health check.

- O engine é criado no import (lazy: não conecta até a primeira query).
- `get_db()` é a dependency de sessão usada pelos repositories.
- `check_database()` roda `SELECT 1` para o health check.
"""

from collections.abc import AsyncGenerator

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import settings

# Engine assíncrono (driver asyncpg, derivado em config.database_url_async).
engine: AsyncEngine = create_async_engine(
    settings.database_url_async,
    echo=settings.DB_ECHO,
    pool_size=settings.DB_POOL_SIZE,
    max_overflow=settings.DB_MAX_OVERFLOW,
    pool_timeout=settings.DB_POOL_TIMEOUT,
    pool_pre_ping=True,  # revalida conexões ociosas antes de usar
)

# Session factory. expire_on_commit=False evita queries extras após commit.
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency FastAPI: fornece uma sessão async e garante o fechamento."""
    async with AsyncSessionLocal() as session:
        yield session


async def check_database() -> None:
    """Health check: executa `SELECT 1`. Levanta exceção se o banco estiver fora."""
    async with engine.connect() as conn:
        await conn.execute(text("SELECT 1"))


async def dispose_engine() -> None:
    """Fecha o pool de conexões (shutdown da app / teardown de testes)."""
    await engine.dispose()
