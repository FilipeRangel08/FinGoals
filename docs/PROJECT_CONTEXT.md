# 🎯 FinGoals — Contexto do Projeto

## 📌 Visão Geral
- **Nome:** FinGoals
- **Tipo:** PWA de **controle financeiro para casais** (offline-first, com cara de app)
- **Propósito:** casais se organizarem, decidirem juntos de forma consciente e alcançarem objetivos
- **Stack:** FastAPI + PostgreSQL + Redis + React/Vite (PWA)
- **Objetivo de aprendizado:** evoluir de júnior → pleno em fullstack (build in public)

## 🛠️ Stack Técnica Definida
### Backend
- Python 3.12
- FastAPI (async)
- SQLAlchemy 2.0 (ORM async) + asyncpg (app) / psycopg (Alembic)
- PostgreSQL (banco principal) + Alembic (migrations)
- Redis (cache, blacklist de JWT, futuro pub/sub para tempo real)
- Pydantic v2 + Pydantic Settings
- **Auth:** PyJWT (JWT) + pwdlib/Argon2id (hash de senha)
- uv (gerenciador de pacotes)

### Frontend (planejado)
- **React + Vite + PWA offline-first** (`vite-plugin-pwa` / Workbox)
- TypeScript + TailwindCSS
- Mobile-first ("app, não site"), com boa usabilidade no desktop
- Dados locais em IndexedDB + camada de sync (IDs UUID no cliente, escrita idempotente)
- Estado de servidor com TanStack Query (refetch on focus + polling = "quase tempo real")

### DevOps
- Docker + Docker Compose (Postgres + Redis + Adminer)
- Git + GitHub / GitHub Actions (CI/CD futuro)

## 📁 Estrutura de Pastas Atual (real)
```
FinGoals/
├── backend/
│   ├── app/
│   │   ├── core/
│   │   │   └── config.py        ✅ (Pydantic Settings — funciona)
│   │   └── __init__.py
│   ├── test_config.py           (script de sanity, não é teste pytest)
│   ├── pyproject.toml           ✅
│   └── uv.lock
├── docker-compose.yml           ✅ (Postgres + Redis + Adminer)
├── docker/postgres/init.sql     ✅
├── .env / .env.example          ✅
└── docs/
```

## ✅ O Que Já Foi Construído (código real)
- [x] `config.py` — Pydantic Settings v2 (drivers async/sync, CORS, JWT, Redis, SMTP, rate limit)
- [x] Infra Docker (Postgres 16 + Redis 7 + Adminer, com healthchecks)
- [x] `pyproject.toml` com Ruff + mypy strict + pytest configurados

## 🚧 A Verdade do Estado Atual
- ⚠️ **A API ainda não sobe** — não existe `main.py` nem `database.py`.
- Alembic não configurado, sem migrations, nenhum model existe ainda.
- Todo o resto (auth, endpoints, frontend) ainda é documentação, não código.

## 📅 Próximos Passos (ver `07-roadmap.md`)
1. Fase 0 — sanear dívida técnica *(feito: Argon2, PyJWT, Python 3.12, driver sync, JWT 15min)*
2. Fase 1 — fundação executável: `database.py` async → `Base` → Alembic → `main.py` + `/health`
3. Primeira migration = núcleo do casal: `households` + `users` + `household_members`
4. Fase 2 — auth + convites (com `household` criado no cadastro)

## 💡 Decisões Importantes
- **Household como agregado central** (não `couple`): N membros no banco, regra força 2; cobre o
  estado de 1 membro antes do convite e vira "família" no futuro sem migration.
- **Privacidade por coluna** (`visibility` shared|private + `payer_user_id`), não árvore de dados separada.
- **Autorização multi-tenant desde o dia 1:** toda query filtra por `household_id` via dependency; nunca confiar em `household_id` do cliente.
- **Tempo real: básico primeiro.** "Quase tempo real" (polling/refetch) no MVP; push (SSE + Redis) depois.
- **Entrada manual no MVP** (sem Open Finance) — registrar junto cria consciência.
- **Argon2id + PyJWT** em vez de bcrypt/passlib/python-jose (libs mortas ou incompatíveis com 3.13).
- **asyncpg** para o app (performance), **psycopg** para o Alembic (síncrono).

## 🐛 Problemas Resolvidos
1. `CORS_ORIGINS` falhando no parse JSON → `Annotated[list[str], NoDecode]` + validator.
2. `database_url_sync` retornava a URL crua → agora deriva `+psycopg` (sync) e `+asyncpg` (async).
3. `.env.example` estava fora de sincronia com o `config.py` → reescrito para bater campo a campo.
