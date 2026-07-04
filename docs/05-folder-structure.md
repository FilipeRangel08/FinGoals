# 📁 Estrutura de Pastas — FinGoals

> Organização baseada em **Feature-First** (agrupar por funcionalidade, não por tipo) para o backend,
> e um PWA **React + Vite offline-first** para o frontend.

---

## 🎯 Filosofia da Estrutura

1. **Feature-First** — agrupa arquivos por funcionalidade (`modules/transactions/`), não por tipo.
2. **Separação de camadas dentro da feature** — `router → service → repository → model`.
3. **Single Responsibility** — cada arquivo faz uma coisa.
4. **Imports absolutos** — evita `../../../`.
5. **Escalável** — adicionar feature não bagunça o projeto (ex.: deletar `modules/goals/` remove a feature inteira).

---

## 🏗️ Estrutura Geral do Monorepo

```plaintext
fingoals/
├── backend/                 # 🐍 API FastAPI (Python 3.12)
├── frontend/                # ⚛️ Interface React + Vite (PWA offline-first)
├── docs/                    # 📚 Documentação
├── scripts/                 # 🛠️ Scripts utilitários
├── docker-compose.yml       # 🐳 Postgres + Redis + Adminer
├── docker/postgres/init.sql
├── .gitignore
├── .env.example
└── README.md
```

---

## 🐍 BACKEND — FastAPI + SQLAlchemy (Feature-First)

```plaintext
backend/
├── app/
│   ├── core/                      # ⚙️ Infra transversal
│   │   ├── config.py              # Pydantic Settings
│   │   ├── database.py            # engine async + session
│   │   ├── base.py                # Base declarativa + mixins (id/timestamps/HouseholdScoped)
│   │   ├── security.py            # JWT (PyJWT), hash (Argon2id/pwdlib)
│   │   └── logger.py
│   │
│   ├── modules/                   # 📦 Uma pasta por feature
│   │   ├── auth/
│   │   │   ├── router.py          # endpoints HTTP
│   │   │   ├── service.py         # regra de negócio
│   │   │   ├── schemas.py         # DTOs Pydantic
│   │   │   └── dependencies.py    # get_current_user, get_current_household
│   │   ├── households/
│   │   │   ├── router.py service.py repository.py schemas.py models.py
│   │   ├── invitations/
│   │   ├── accounts/
│   │   ├── categories/
│   │   ├── transactions/
│   │   ├── budgets/
│   │   ├── goals/
│   │   └── dashboard/
│   │
│   ├── shared/                    # 🔄 Reutilizável (exceptions, pagination, responses, utils)
│   ├── infra/                     # 🏭 redis_client.py, mail.py, storage.py
│   └── main.py                    # 🚀 Entrypoint FastAPI
│
├── alembic/                       # 🗄️ Migrations (driver síncrono psycopg)
│   ├── versions/
│   ├── env.py
│   └── alembic.ini
│
├── tests/                         # 🧪 conftest.py + test_* por módulo
├── scripts/                       # seed.py (categorias globais), etc.
├── .env / .env.example
├── pyproject.toml
├── uv.lock
└── Dockerfile
```

### 💡 Responsabilidades de cada camada

| Arquivo | Responsabilidade |
|---|---|
| `router.py` | Recebe HTTP, valida entrada, chama service |
| `service.py` | Regra de negócio, orquestração |
| `repository.py` | Acesso ao banco — **sempre filtra por `household_id` da sessão** |
| `schemas.py` | Validação de entrada/saída (Pydantic) |
| `models.py` | Tabelas (SQLAlchemy ORM) |
| `dependencies.py` | Injeção (auth, db session, household atual) |

---

## ⚛️ FRONTEND — React + Vite + PWA (offline-first)

> App-like e leve, funciona offline, instalável no celular; boa usabilidade também no desktop.

```plaintext
frontend/
├── src/
│   ├── main.tsx                   # bootstrap React
│   ├── App.tsx                    # rotas (React Router)
│   ├── routes/                    # páginas
│   │   ├── auth/                  # login, register, aceitar-convite
│   │   ├── dashboard/             # painel "sobra do casal"
│   │   ├── transactions/
│   │   ├── budgets/
│   │   ├── goals/
│   │   └── money-date/            # reunião financeira guiada
│   │
│   ├── components/                # 🧩 UI
│   │   ├── ui/                    # base (button, input, card, dialog, toast)
│   │   ├── layout/                # AppShell, BottomNav (mobile), Sidebar (desktop)
│   │   └── features/              # TransactionForm, BudgetGauge, GoalProgress...
│   │
│   ├── hooks/                     # useAuth, useHousehold, useTransactions (TanStack Query)
│   ├── lib/
│   │   ├── api.ts                 # cliente HTTP (fetch/axios) + interceptors JWT
│   │   ├── queryClient.ts         # TanStack Query (refetchOnWindowFocus + polling)
│   │   ├── db.ts                  # IndexedDB (dados locais offline)
│   │   ├── sync.ts                # camada de sync (IDs no cliente, escrita idempotente)
│   │   └── utils.ts               # formatCurrency, cn...
│   │
│   ├── services/                  # auth.service, transactions.service...
│   ├── store/                     # estado global leve (Zustand): auth, ui
│   ├── types/                     # tipos TS (user, household, transaction...)
│   └── styles/                    # Tailwind + CSS global
│
├── public/                        # ícones PWA, manifest assets
├── index.html
├── vite.config.ts                 # inclui vite-plugin-pwa (Workbox)
├── tailwind.config.ts
├── tsconfig.json
├── package.json
└── Dockerfile
```

**PWA / offline-first:** `vite-plugin-pwa` (Workbox) gera o service worker e o manifest. Dados de
leitura vão pra cache; escritas offline vão pra IndexedDB e sincronizam quando reconecta (usando
`idempotency_key` para não duplicar). IDs UUID gerados no cliente garantem registros estáveis offline.

---

## 📚 DOCS — Documentação

```plaintext
docs/
├── 00-overview.md          # Visão geral (casais)
├── 01-architecture.md      # Arquitetura e padrões
├── 02-tech-stack.md        # Stack
├── 03-database-schema.md   # Modelo household
├── 04-api-endpoints.md     # API (atualizar na fase de auth)
├── 05-folder-structure.md  # Este arquivo
├── 06-setup.md             # Setup do ambiente
├── 07-roadmap.md           # Roadmap (casais)
├── 08-conventions.md       # Convenções
├── PROJECT_CONTEXT.md      # Contexto vivo
└── linkedin/               # Posts de build in public
```

---

## 📏 Regras de Ouro

### ✅ Faça
1. Um arquivo, uma responsabilidade.
2. Agrupe por feature (`modules/transactions/`).
3. Imports absolutos (`@/` no frontend; `app.modules...` no backend).
4. Repository **sempre** filtra por `household_id`.

### ❌ Evite
1. Arquivos gigantes (~300 linhas máx).
2. Router acessando o banco direto (vai via service → repository).
3. Componente de UI fazendo chamada de API.
4. Confiar em `household_id` vindo do cliente.

---

## 💡 Dica do Dev

> **Feature-First > Type-First.** Se um dia precisar remover a feature de "metas", basta deletar
> `modules/goals/`. Sem caça ao tesouro em 10 pastas — e o onboarding de quem chega no projeto fica
> muito mais rápido, porque a estrutura já conta o domínio do negócio.
