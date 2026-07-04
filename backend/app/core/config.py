"""
🎯 Configurações Globais da Aplicação - FinGoals
================================================
Centraliza todas as variáveis de ambiente usando Pydantic Settings.

Por que Pydantic Settings?
- ✅ Valida tipos automaticamente (str, int, bool, URL)
- ✅ Falha rápido se faltar variável obrigatória
- ✅ Autocomplete na IDE (type hints)
- ✅ Carrega do .env automaticamente
- ✅ Padrão da indústria em projetos FastAPI

Uso:
    from app.core.config import settings
    print(settings.DATABASE_URL)
"""

from functools import lru_cache
from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field, PostgresDsn, RedisDsn, field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict
from sqlalchemy import make_url

# ============================================
# 📍 LOCALIZAÇÃO DO ARQUIVO .env
# ============================================
# __file__ = backend/app/core/config.py
# .parent  = backend/app/core/
# .parent  = backend/app/
# .parent  = backend/
# .parent  = FinGoals/  ← raiz do projeto
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
ENV_FILE_PATH = PROJECT_ROOT / ".env"


class Settings(BaseSettings):
    """
    Configurações da aplicação carregadas do .env

    Todas as variáveis são validadas no startup.
    Se algo estiver errado, a aplicação NÃO sobe (fail-fast).
    """

    # ============================================
    # 🔧 CONFIGURAÇÃO DO PYDANTIC
    # ============================================
    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE_PATH),    # 🎯 Caminho absoluto pro .env da raiz
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # ============================================
    # 🌍 AMBIENTE
    # ============================================
    ENVIRONMENT: Literal["development", "staging", "production"] = Field(
        default="development",
        description="Ambiente de execução da aplicação",
    )
    DEBUG: bool = Field(
        default=True,
        description="Modo debug (logs detalhados, reload automático)",
    )

    # ============================================
    # 📱 APLICAÇÃO
    # ============================================
    APP_NAME: str = Field(default="FinGoals API")
    APP_VERSION: str = Field(default="0.1.0")
    APP_DESCRIPTION: str = Field(
        default="API REST para gestão financeira pessoal",
    )
    API_V1_PREFIX: str = Field(default="/api/v1")

    # ============================================
    # 🌐 SERVIDOR
    # ============================================
    HOST: str = Field(default="0.0.0.0")
    PORT: int = Field(default=8000)

        # ✅ Depois (usa NoDecode pra evitar parse JSON automático)
    CORS_ORIGINS: Annotated[list[str], NoDecode] = Field(
        default=[
            "http://localhost:3000",
            "http://localhost:5173",
            "http://127.0.0.1:3000",
        ],
        description="Lista de origens permitidas para CORS",
    )


    # ============================================
    # 🗄️ BANCO DE DADOS (PostgreSQL)
    # ============================================
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str
    POSTGRES_HOST: str = Field(default="localhost")
    POSTGRES_PORT: int = Field(default=5432)
    DATABASE_URL: PostgresDsn

    # Pool de conexões (otimização)
    DB_POOL_SIZE: int = Field(default=5, description="Conexões persistentes")
    DB_MAX_OVERFLOW: int = Field(default=10, description="Conexões extras sob demanda")
    DB_POOL_TIMEOUT: int = Field(default=30, description="Timeout para obter conexão (s)")
    DB_ECHO: bool = Field(default=False, description="Logar SQL queries (dev)")

    # ============================================
    # 🧠 REDIS (Cache + Blacklist JWT)
    # ============================================
    REDIS_PASSWORD: str
    REDIS_HOST: str = Field(default="localhost")
    REDIS_PORT: int = Field(default=6379)
    REDIS_URL: RedisDsn
    REDIS_CACHE_TTL: int = Field(default=300, description="TTL padrão do cache (s)")

    # ============================================
    # 🔐 SEGURANÇA E JWT
    # ============================================
    SECRET_KEY: str = Field(
        ...,  # ... = obrigatório
        min_length=32,
        description="Chave secreta para assinar JWTs (mínimo 32 chars)",
    )
    JWT_ALGORITHM: str = Field(default="HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=15)
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7)

    # Hash de senha: Argon2id via pwdlib (parâmetros seguros por padrão,
    # sem necessidade de configuração de rounds como no bcrypt).

    # ============================================
    # 📧 EMAIL (SMTP)
    # ============================================
    SMTP_HOST: str = Field(default="smtp.gmail.com")
    SMTP_PORT: int = Field(default=587)
    SMTP_USER: str = Field(default="")
    SMTP_PASSWORD: str = Field(default="")
    SMTP_FROM_EMAIL: str = Field(default="noreply@fingoals.com")
    SMTP_FROM_NAME: str = Field(default="FinGoals")
    SMTP_TLS: bool = Field(default=True)

    # ============================================
    # 📊 LOGS
    # ============================================
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO",
    )
    LOG_FORMAT: Literal["json", "text"] = Field(default="text")

    # ============================================
    # ⚡ RATE LIMITING
    # ============================================
    RATE_LIMIT_PER_MINUTE: int = Field(default=60)
    RATE_LIMIT_LOGIN_PER_MINUTE: int = Field(default=5)

    # ============================================
    # ✅ VALIDADORES CUSTOMIZADOS
    # ============================================
    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: str | list[str]) -> list[str]:
        """
        Permite definir CORS_ORIGINS como string separada por vírgula no .env:
        CORS_ORIGINS=http://localhost:3000,http://localhost:5173
        """
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    @field_validator("SECRET_KEY")
    @classmethod
    def validate_secret_key(cls, v: str) -> str:
        """Garante que a SECRET_KEY não seja um valor padrão inseguro."""
        insecure_values = ["changeme", "secret", "your-secret-key", "default"]
        if v.lower() in insecure_values:
            raise ValueError(
                "❌ SECRET_KEY insegura! Gere uma chave forte com: "
                "python -c 'import secrets; print(secrets.token_urlsafe(64))'"
            )
        return v

    @model_validator(mode="after")
    def validate_production_hardening(self) -> "Settings":
        """
        Fail-fast em produção: bloqueia configs perigosas que passariam batido
        em dev. Não roda fora de production.
        """
        if self.ENVIRONMENT != "production":
            return self

        problems: list[str] = []

        if "*" in self.CORS_ORIGINS:
            problems.append("CORS_ORIGINS não pode conter '*' em produção (com allow_credentials).")
        non_https = [o for o in self.CORS_ORIGINS if not o.startswith("https://")]
        if non_https:
            problems.append(f"CORS_ORIGINS deve usar https em produção: {non_https}")

        if self.SECRET_KEY.startswith("troque_por_") or len(self.SECRET_KEY) < 64:
            problems.append(
                "SECRET_KEY de produção deve ter entropia real (>=64 chars) e não o valor de exemplo."
            )

        if self.DEBUG:
            problems.append("DEBUG deve ser false em produção.")

        if problems:
            raise ValueError("Configuração de produção insegura:\n- " + "\n- ".join(problems))
        return self

    # ============================================
    # 🎯 PROPRIEDADES COMPUTADAS (atalhos)
    # ============================================
    @property
    def is_development(self) -> bool:
        """Atalho: settings.is_development"""
        return self.ENVIRONMENT == "development"

    @property
    def is_production(self) -> bool:
        """Atalho: settings.is_production"""
        return self.ENVIRONMENT == "production"

    @property
    def database_url_async(self) -> str:
        """URL assíncrona (asyncpg) — usada pela aplicação FastAPI.

        Troca o driver de forma determinística (via make_url), independente do
        esquema de entrada ('postgres://', 'postgresql://' ou já com driver).
        """
        return (
            make_url(str(self.DATABASE_URL))
            .set(drivername="postgresql+asyncpg")
            .render_as_string(hide_password=False)
        )

    @property
    def database_url_sync(self) -> str:
        """URL síncrona (psycopg) — usada pelo Alembic nas migrations."""
        return (
            make_url(str(self.DATABASE_URL))
            .set(drivername="postgresql+psycopg")
            .render_as_string(hide_password=False)
        )


# ============================================
# 🚀 INSTÂNCIA GLOBAL (Singleton via cache)
# ============================================
@lru_cache
def get_settings() -> Settings:
    """
    Retorna a instância única de Settings (padrão Singleton).

    O @lru_cache garante que Settings() seja chamado UMA VEZ só,
    evitando releitura do .env a cada request.

    Use assim:
        from app.core.config import settings
        print(settings.DATABASE_URL)
    """
    return Settings()  # type: ignore[call-arg]


# Instância exportada para uso direto
settings = get_settings()
