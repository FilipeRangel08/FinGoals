# 📁 Estrutura de Pastas — FinGoals

> Organização do projeto baseada em **Clean Architecture** e **Feature-First**, separando responsabilidades por camadas e funcionalidades para facilitar manutenção e escalabilidade.

---

## 🎯 Filosofia da Estrutura

1. **Feature-First** — Agrupa arquivos por funcionalidade, não por tipo
2. **Clean Architecture** — Separação clara entre regras de negócio, infraestrutura e apresentação
3. **Single Responsibility** — Cada arquivo tem uma única responsabilidade
4. **Imports absolutos** — Evita `../../../` infinitos
5. **Escalável** — Adicionar novas features não bagunça o projeto

---

## 🏗️ Estrutura Geral do Monorepo

```plaintext
fingoals/
├── backend/                 # 🐍 API FastAPI (Python)
├── frontend/                # ⚛️ Interface Next.js (React)
├── docs/                    # 📚 Documentação
├── scripts/                 # 🛠️ Scripts utilitários
├── docker-compose.yml       # 🐳 Orquestração dos serviços
├── .gitignore
├── .editorconfig            # Padronização entre editores
├── .env.example
└── README.md
```

---

## 🐍 BACKEND — FastAPI + SQLAlchemy

```plaintext
backend/
├── app/
│   ├── core/                      # ⚙️ Configurações globais
│   │   ├── __init__.py
│   │   ├── config.py              # Variáveis de ambiente (Pydantic Settings)
│   │   ├── database.py            # Conexão com PostgreSQL
│   │   ├── security.py            # JWT, bcrypt, hash
│   │   └── logger.py              # Configuração de logs
│   │
│   ├── modules/                   # 📦 Features (Feature-First)
│   │   ├── auth/
│   │   │   ├── __init__.py
│   │   │   ├── router.py          # Endpoints HTTP
│   │   │   ├── service.py         # Regras de negócio
│   │   │   ├── schemas.py         # Validação Pydantic
│   │   │   └── dependencies.py    # Dependências FastAPI
│   │   │
│   │   ├── users/
│   │   │   ├── __init__.py
│   │   │   ├── router.py
│   │   │   ├── service.py
│   │   │   ├── repository.py      # Acesso ao banco
│   │   │   ├── schemas.py
│   │   │   └── models.py          # SQLAlchemy ORM
│   │   │
│   │   ├── metas/
│   │   │   ├── router.py
│   │   │   ├── service.py
│   │   │   ├── repository.py
│   │   │   ├── schemas.py
│   │   │   └── models.py
│   │   │
│   │   ├── transacoes/
│   │   │   └── ...
│   │   │
│   │   ├── categorias/
│   │   │   └── ...
│   │   │
│   │   └── dashboard/
│   │       ├── router.py
│   │       ├── service.py
│   │       └── schemas.py
│   │
│   ├── shared/                    # 🔄 Código reutilizável
│   │   ├── __init__.py
│   │   ├── exceptions.py          # Exceções customizadas
│   │   ├── middlewares.py         # Middlewares (CORS, logs, etc)
│   │   ├── pagination.py          # Helpers de paginação
│   │   ├── responses.py           # Padronização de respostas
│   │   └── utils.py               # Funções utilitárias
│   │
│   ├── infra/                     # 🏭 Infraestrutura
│   │   ├── redis_client.py        # Cliente Redis (cache, blacklist JWT)
│   │   ├── mail.py                # Envio de emails
│   │   └── storage.py             # Upload de arquivos (S3, local)
│   │
│   └── main.py                    # 🚀 Entrypoint do FastAPI
│
├── alembic/                       # 🗄️ Migrações do banco
│   ├── versions/
│   │   └── 001_initial_migration.py
│   ├── env.py
│   └── alembic.ini
│
├── tests/                         # 🧪 Testes automatizados
│   ├── conftest.py                # Fixtures pytest
│   ├── test_auth.py
│   ├── test_metas.py
│   └── test_transacoes.py
│
├── scripts/
│   ├── seed.py                    # Popular banco com dados iniciais
│   └── create_admin.py
│
├── .env.example
├── .env
├── requirements.txt               # Dependências Python
├── pyproject.toml                 # Configurações do projeto
├── pytest.ini
├── Dockerfile
└── README.md
```

### 💡 Responsabilidades de cada camada

| Camada          | Responsabilidade                                    |
|-----------------|-----------------------------------------------------|
| **router.py**   | Recebe HTTP, valida entrada, chama service          |
| **service.py**  | Regras de negócio, orquestração                     |
| **repository.py** | Acesso ao banco (queries SQLAlchemy)              |
| **schemas.py**  | Validação de entrada/saída (Pydantic)               |
| **models.py**   | Definição das tabelas (SQLAlchemy ORM)              |
| **dependencies.py** | Injeção de dependências (auth, db session)      |

---

## ⚛️ FRONTEND — Next.js 14 + TypeScript

```plaintext
frontend/
├── src/
│   ├── app/                       # 📍 App Router (Next 13+)
│   │   ├── (auth)/                # Group route (não afeta URL)
│   │   │   ├── login/
│   │   │   │   └── page.tsx
│   │   │   ├── register/
│   │   │   │   └── page.tsx
│   │   │   └── layout.tsx         # Layout das páginas de auth
│   │   │
│   │   ├── (dashboard)/
│   │   │   ├── dashboard/
│   │   │   │   └── page.tsx
│   │   │   ├── metas/
│   │   │   │   ├── page.tsx
│   │   │   │   └── [id]/
│   │   │   │       └── page.tsx
│   │   │   ├── transacoes/
│   │   │   │   └── page.tsx
│   │   │   ├── categorias/
│   │   │   │   └── page.tsx
│   │   │   └── layout.tsx         # Sidebar + Header
│   │   │
│   │   ├── api/                   # API Routes (BFF, se necessário)
│   │   ├── layout.tsx             # Root layout
│   │   ├── page.tsx               # Landing page (/)
│   │   ├── loading.tsx            # Loading global
│   │   ├── error.tsx              # Error boundary
│   │   └── not-found.tsx          # 404
│   │
│   ├── components/                # 🧩 Componentes React
│   │   ├── ui/                    # Componentes base (shadcn/ui)
│   │   │   ├── button.tsx
│   │   │   ├── input.tsx
│   │   │   ├── card.tsx
│   │   │   ├── dialog.tsx
│   │   │   └── toast.tsx
│   │   │
│   │   ├── layout/                # Estrutura visual
│   │   │   ├── Header.tsx
│   │   │   ├── Sidebar.tsx
│   │   │   ├── Footer.tsx
│   │   │   └── UserMenu.tsx
│   │   │
│   │   └── features/              # Componentes específicos
│   │       ├── metas/
│   │       │   ├── MetaCard.tsx
│   │       │   ├── MetaForm.tsx
│   │       │   └── MetaProgress.tsx
│   │       ├── transacoes/
│   │       │   ├── TransacaoList.tsx
│   │       │   ├── TransacaoForm.tsx
│   │       │   └── TransacaoFilters.tsx
│   │       └── dashboard/
│   │           ├── ResumoCard.tsx
│   │           ├── GraficoCategorias.tsx
│   │           └── GraficoEvolucao.tsx
│   │
│   ├── hooks/                     # 🪝 Custom Hooks
│   │   ├── useAuth.ts
│   │   ├── useDebounce.ts
│   │   ├── useLocalStorage.ts
│   │   └── useMetas.ts            # React Query hooks
│   │
│   ├── lib/                       # 🛠️ Utilitários
│   │   ├── api.ts                 # Cliente Axios configurado
│   │   ├── utils.ts               # cn(), formatCurrency, etc
│   │   ├── validators.ts          # Schemas Zod
│   │   └── constants.ts           # Constantes globais
│   │
│   ├── services/                  # 🌐 Chamadas à API
│   │   ├── auth.service.ts
│   │   ├── metas.service.ts
│   │   ├── transacoes.service.ts
│   │   └── dashboard.service.ts
│   │
│   ├── store/                     # 🗃️ Estado global (Zustand)
│   │   ├── auth.store.ts
│   │   └── ui.store.ts            # Tema, sidebar aberta, etc
│   │
│   ├── types/                     # 📝 Tipos TypeScript
│   │   ├── user.ts
│   │   ├── meta.ts
│   │   ├── transacao.ts
│   │   └── api.ts                 # Tipos genéricos de API
│   │
│   ├── styles/                    # 🎨 Estilos globais
│   │   └── globals.css            # Tailwind + CSS custom
│   │
│   └── middleware.ts              # Next.js middleware (auth guard)
│
├── public/                        # Assets estáticos
│   ├── images/
│   ├── icons/
│   └── favicon.ico
│
├── tests/                         # 🧪 Testes
│   ├── components/
│   └── e2e/                       # Playwright
│
├── .env.local
├── .env.example
├── next.config.js
├── tailwind.config.ts
├── tsconfig.json
├── package.json
├── Dockerfile
└── README.md
```

---

## 📚 DOCS — Documentação

```plaintext
docs/
├── 00-overview.md                 # Visão geral do projeto
├── 01-architecture.md             # Arquitetura e padrões
├── 02-tech-stack.md               # Stack tecnológica
├── 03-database-schema.md          # Modelagem do banco
├── 04-api-endpoints.md            # Documentação da API
├── 05-folder-structure.md         # Este arquivo
├── 06-setup.md                    # Configuração do ambiente
├── 07-deployment.md               # Deploy em produção (futuro)
└── images/                        # Diagramas e screenshots
    ├── architecture.png
    └── er-diagram.png
```

---

## 🛠️ SCRIPTS — Utilitários

```plaintext
scripts/
├── setup.sh                       # Setup inicial do projeto
├── reset-db.sh                    # Resetar banco de dados
├── backup.sh                      # Backup do PostgreSQL
└── deploy.sh                      # Script de deploy
```

---

## 📏 Regras de Ouro da Organização

### ✅ Faça

1. **Um arquivo, uma responsabilidade** — `users.service.py` cuida só de users
2. **Nomes descritivos** — `MetaCard.tsx` é melhor que `Card.tsx`
3. **Imports absolutos** — Configure `@/` no `tsconfig.json`/`pyproject.toml`
4. **Index files para exports limpos** — `from app.modules.users import service`
5. **Agrupe por feature** — Tudo de "metas" fica em `modules/metas/`

### ❌ Evite

1. **Arquivos gigantes** — Máximo ~300 linhas
2. **Misturar camadas** — Router NÃO acessa o banco direto, sempre via Service → Repository
3. **Componentes acoplados** — Componente de UI não deve fazer chamada de API
4. **Lógica de negócio no Controller/Router** — Mova para Service
5. **Imports relativos longos** — `../../../utils` é um anti-pattern

---

## 🔧 Configuração de Imports Absolutos

### Python (`pyproject.toml`)

```toml
[tool.pytest.ini_options]
pythonpath = ["."]

# Permite: from app.modules.users import service
```

### TypeScript (`tsconfig.json`)

```json
{
  "compilerOptions": {
    "baseUrl": ".",
    "paths": {
      "@/*": ["./src/*"],
      "@/components/*": ["./src/components/*"],
      "@/hooks/*": ["./src/hooks/*"],
      "@/lib/*": ["./src/lib/*"]
    }
  }
}
```

Agora você pode importar assim:

```typescript
// ❌ Antes
import { Button } from '../../../components/ui/button'

// ✅ Depois
import { Button } from '@/components/ui/button'
```

---

## 🎨 Convenções de Nomenclatura

| Tipo                  | Convenção           | Exemplo                    |
|-----------------------|---------------------|----------------------------|
| **Pastas**            | `kebab-case`        | `user-profile/`            |
| **Componentes React** | `PascalCase`        | `MetaCard.tsx`             |
| **Hooks**             | `camelCase` + `use` | `useAuth.ts`               |
| **Arquivos Python**   | `snake_case`        | `user_service.py`          |
| **Classes Python**    | `PascalCase`        | `class UserService:`       |
| **Variáveis/funções** | `snake_case` (Py) / `camelCase` (JS) | `get_user()` / `getUser()` |
| **Constantes**        | `UPPER_SNAKE_CASE`  | `MAX_RETRIES = 3`          |
| **Tipos/Interfaces TS** | `PascalCase`      | `interface UserData`       |

---

## 💡 Dica do Dev

> **Feature-First > Type-First**  
> Ao invés de agrupar por tipo (`/controllers`, `/services`, `/models`), agrupe por **feature** (`/users`, `/metas`, `/transacoes`).  
> 
> **Por quê?** Se um dia você precisar **remover** a feature de "metas", basta deletar a pasta `modules/metas/` inteira. Sem caça ao tesouro em 10 pastas diferentes! 🎯
> 
> **Bônus:** Onboarding de novos devs fica muito mais rápido — eles entendem o domínio do negócio só olhando a estrutura de pastas.
