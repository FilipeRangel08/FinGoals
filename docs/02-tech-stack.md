# ⚙️ Tech Stack — FinGoals

## Backend

| Tecnologia | Versão | Por quê? |
|------------|--------|----------|
| **Python** | 3.12 | Sintaxe limpa, ecossistema rico |
| **FastAPI** | 0.110+ | Async nativo, docs automáticas, rápido |
| **SQLAlchemy** | 2.0+ | ORM maduro, type-safe |
| **Pydantic** | 2.0+ | Validação de dados poderosa |
| **Alembic** | 1.13+ | Migrations do banco |
| **JWT (PyJWT)** | 2.10+ | Autenticação stateless (python-jose está morto/CVE) |
| **pwdlib + Argon2id** | 0.2+ | Hash de senha memory-hard (bcrypt/passlib incompatível com 3.13) |
| **asyncpg / psycopg** | - | Driver async (app) / síncrono (Alembic) |
| **pytest** | 8.0+ | Testes automatizados |

## Frontend

| Tecnologia | Versão | Por quê? |
|------------|--------|----------|
| **React** | 18+ | Mais usado no mercado |
| **Vite** | 5+ | Build ultra-rápido |
| **vite-plugin-pwa** | 0.20+ | Service worker + manifest (offline-first, instalável) |
| **TanStack Query** | 5+ | Estado de servidor + "quase tempo real" (refetch/polling) |
| **IndexedDB (idb)** | - | Dados locais offline + camada de sync |
| **Zustand** | 4+ | Estado global leve (auth, UI) |
| **TailwindCSS** | 3+ | Estilização produtiva |
| **React Router** | 6+ | Navegação SPA |
| **Recharts** | 2+ | Gráficos do dashboard |

## Banco de Dados

- **PostgreSQL 16** → relacional, robusto, gratuito
- **Redis** → cache, blacklist de JWT (`jti`) e, no futuro, pub/sub para tempo real (SSE)

## DevOps & Ferramentas

- **Git + GitHub** → versionamento
- **Docker** → containerização
- **GitHub Actions** → CI/CD
- **Ruff** → linting + formatação Python (substitui Black, isort e flake8)
- **mypy** → checagem de tipos (strict)
- **uv** → gerenciador de pacotes Python
- **ESLint + Prettier** → linting JS/React
