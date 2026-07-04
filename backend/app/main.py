"""
🚀 Entrypoint da API — FinGoals
===============================
Instância FastAPI com lifespan (fecha recursos no shutdown), CORS e o
endpoint `/health` que prova a fundação viva: fala com Postgres + Redis
ponta a ponta.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from loguru import logger

from app.core.config import settings
from app.core.database import check_database, dispose_engine
from app.infra.redis_client import check_redis, close_redis
from app.modules.auth.router import router as auth_router
from app.modules.households.router import router as households_router
from app.shared.exceptions import DomainError


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Startup/shutdown: no shutdown, libera o pool do banco e o Redis."""
    yield
    await dispose_engine()
    await close_redis()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=settings.APP_DESCRIPTION,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(DomainError)
async def _domain_error_handler(_request: Request, exc: DomainError) -> JSONResponse:
    """Traduz exceções de domínio (services) para respostas HTTP."""
    return JSONResponse({"detail": exc.message}, status_code=exc.status_code)


app.include_router(auth_router, prefix=settings.API_V1_PREFIX)
app.include_router(households_router, prefix=settings.API_V1_PREFIX)


@app.get("/health", tags=["health"])
async def health() -> JSONResponse:
    """
    Health check ponta a ponta.

    Retorna 200 se Postgres e Redis respondem; 503 (com detalhe) se algum
    estiver fora. Nunca levanta 500 — degrada de forma controlada.
    """
    checks: dict[str, str] = {}

    try:
        await check_database()
        checks["database"] = "ok"
    except Exception as exc:  # noqa: BLE001 — health check reporta, não propaga
        logger.warning("Health check do banco falhou: {}", repr(exc))
        checks["database"] = "down"

    try:
        await check_redis()
        checks["redis"] = "ok"
    except Exception as exc:  # noqa: BLE001
        logger.warning("Health check do Redis falhou: {}", repr(exc))
        checks["redis"] = "down"

    healthy = all(v == "ok" for v in checks.values())
    return JSONResponse(
        {"status": "ok" if healthy else "unhealthy", **checks},
        status_code=200 if healthy else 503,
    )
