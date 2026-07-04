# 🗄️ Modelo de Banco de Dados — FinGoals (Casais)

> Estrutura das tabelas para o modelo de **finanças de casal**. O agregado central é o
> **`household`** (espaço compartilhado): todo dado financeiro pertence a um household, nunca
> diretamente a um usuário.

---

## 📌 Visão Geral

- **SGBD:** PostgreSQL 16
- **ORM:** SQLAlchemy 2.0 (async)
- **Migrações:** Alembic (driver síncrono psycopg)
- **Convenção:** nomes de tabelas e colunas em **inglês**, `snake_case`, tabelas no plural.
- **Idioma:** código/banco/API em inglês; português só na UI (i18n).

### Regras transversais (valem para toda tabela financeira)
- **PK `UUID`** (default `uuid_generate_v4()`), **gerável no cliente** (offline-first: um registro
  criado offline já nasce com ID estável para sincronizar sem duplicar).
- **`created_at` / `updated_at`** (`TIMESTAMPTZ`, UTC). `updated_at` serve de cursor de sincronização.
- **Soft delete** `deleted_at` (`TIMESTAMPTZ` nullable) em tabelas financeiras — nunca hard delete.
- **Auditoria** `created_by` / `updated_by` (FK → `users.id`) — em app de casal, "quem alterou esse valor?" é requisito.
- **Dinheiro** sempre `NUMERIC(14,2)` (nunca `float`). Saldos são **derivados** de um ledger append-only, não campos mutáveis.
- **Escopo do tenant:** toda tabela de domínio carrega `household_id` (FK, indexado). Nenhuma query
  confia em `household_id` vindo do cliente — ele vem da sessão autenticada.

### O princípio que rege o modelo
`transactions.user_id` do modelo antigo **não vira `household_id` direto**. Ele se desdobra em três eixos:
- **posse** → `household_id` (de quem é o dado: do casal)
- **atribuição** → `payer_user_id` (quem originou/pagou)
- **visibilidade** → `visibility` (`shared` | `private`)

---

## 🧱 Tabelas — Núcleo do Tenant (MVP)

### 👤 `users` — Contas de acesso

| Campo | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | `UUID` | PK | Identificador do usuário |
| `name` | `VARCHAR(120)` | NOT NULL | Nome |
| `email` | `VARCHAR(160)` | UNIQUE, NOT NULL, INDEX | Email de login |
| `password_hash` | `VARCHAR(255)` | NOT NULL | Hash **Argon2id** (pwdlib) |
| `created_at` / `updated_at` | `TIMESTAMPTZ` | DEFAULT now() | Auditoria |

> O usuário deixa de ser dono direto de metas/transações. Ele participa de um ou mais households
> via `household_members`. A renda dele (para divisão) fica em `member_incomes`, não aqui.

### 🏠 `households` — Espaço compartilhado do casal (agregado raiz)

| Campo | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | `UUID` | PK | ID do household |
| `name` | `VARCHAR(120)` | NOT NULL | Ex.: "Ana & Beto" |
| `settlement_currency` | `VARCHAR(3)` | DEFAULT `'BRL'` | Moeda de acerto |
| `created_by` | `UUID` | FK → `users.id` | Quem criou |
| `created_at` / `updated_at` | `TIMESTAMPTZ` | DEFAULT now() | Auditoria |

### 🔗 `household_members` — Vínculo usuário ↔ household

| Campo | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `household_id` | `UUID` | FK → `households.id`, NOT NULL | |
| `user_id` | `UUID` | FK → `users.id`, NOT NULL | |
| `role` | `VARCHAR(20)` | CHECK IN (`owner`,`partner`) | Papel |
| `status` | `VARCHAR(20)` | CHECK IN (`active`,`invited`,`left`,`removed`) | Estado do vínculo |
| `income_share_visible` | `BOOLEAN` | DEFAULT `true` | Consentimento: o parceiro vê minha renda? |
| `created_at` / `updated_at` | `TIMESTAMPTZ` | DEFAULT now() | Auditoria |

- **UNIQUE(`household_id`, `user_id`)** — um usuário não se repete no household.
- Regra de negócio no MVP: **2 membros ativos** (1 durante o estado inicial, antes do convite ser aceito).

### ✉️ `invitations` — Convite do parceiro

| Campo | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `household_id` | `UUID` | FK → `households.id`, NOT NULL | |
| `invited_by` | `UUID` | FK → `users.id`, NOT NULL | Quem convidou |
| `email` | `VARCHAR(160)` | NOT NULL | Email convidado |
| `token_hash` | `VARCHAR(255)` | NOT NULL, INDEX | Hash do token (nunca o token cru) |
| `status` | `VARCHAR(20)` | CHECK IN (`pending`,`accepted`,`expired`,`revoked`) | |
| `expires_at` | `TIMESTAMPTZ` | NOT NULL | Validade (7 dias) |
| `accepted_by` | `UUID` | FK → `users.id`, NULL | Quem aceitou |
| `created_at` | `TIMESTAMPTZ` | DEFAULT now() | |

---

## 💰 Tabelas — Dinheiro (MVP)

### 👛 `accounts` — Carteiras/contas (individual ou conjunta)

| Campo | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `household_id` | `UUID` | FK → `households.id`, NOT NULL, INDEX | |
| `name` | `VARCHAR(80)` | NOT NULL | Ex.: "Conta conjunta", "Nubank da Ana" |
| `ownership` | `VARCHAR(20)` | CHECK IN (`individual`,`joint`) | Tipo de posse |
| `owner_user_id` | `UUID` | FK → `users.id`, NULL | Obrigatório se `individual` |
| `created_at` / `updated_at` / `deleted_at` | `TIMESTAMPTZ` | | |

### 🏷️ `categories` — Categorização

| Campo | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `household_id` | `UUID` | FK → `households.id`, **NULL** = categoria global do sistema | |
| `name` | `VARCHAR(80)` | NOT NULL | Ex.: Groceries, Salary |
| `type` | `VARCHAR(10)` | CHECK IN (`income`,`expense`) | |
| `color` | `VARCHAR(7)` | DEFAULT `'#3B82F6'` | Cor (UI) |

### 💸 `transactions` — Entradas e saídas

| Campo | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | `UUID` | PK (gerável no cliente) | |
| `household_id` | `UUID` | FK → `households.id`, NOT NULL, INDEX | **Posse** (do casal) |
| `account_id` | `UUID` | FK → `accounts.id`, NULL | Carteira de origem |
| `payer_user_id` | `UUID` | FK → `users.id`, NOT NULL | **Atribuição** (quem lançou/pagou) |
| `type` | `VARCHAR(10)` | CHECK IN (`income`,`expense`) | |
| `amount` | `NUMERIC(14,2)` | NOT NULL, CHECK > 0 | Valor |
| `category_id` | `UUID` | FK → `categories.id`, NULL (ON DELETE SET NULL) | |
| `description` | `VARCHAR(200)` | NULL | |
| `visibility` | `VARCHAR(10)` | CHECK IN (`shared`,`private`), DEFAULT `shared` | **Privacidade** |
| `is_split` | `BOOLEAN` | DEFAULT `false` | Tem divisão associada? |
| `occurred_on` | `DATE` | NOT NULL | Data da movimentação |
| `idempotency_key` | `VARCHAR(64)` | NULL, UNIQUE(household_id, idempotency_key) | Evita duplicar no sync offline |
| `created_by` / `updated_by` | `UUID` | FK → `users.id` | Auditoria |
| `created_at` / `updated_at` / `deleted_at` | `TIMESTAMPTZ` | | |

> Transação "pessoal" = `visibility='private'` filtrada por `payer_user_id`. Não existe árvore de
> dados separada para o pessoal — é uma coluna e um filtro.

### 📦 `budgets` — Orçamento por envelope (categoria/mês)

| Campo | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `household_id` | `UUID` | FK → `households.id`, NOT NULL, INDEX | |
| `category_id` | `UUID` | FK → `categories.id`, NOT NULL | |
| `period_month` | `DATE` | NOT NULL (1º dia do mês) | Competência |
| `limit_amount` | `NUMERIC(14,2)` | NOT NULL, CHECK > 0 | Teto do envelope |
| `scope` | `VARCHAR(10)` | CHECK IN (`shared`,`individual`) DEFAULT `shared` | |
| `created_at` / `updated_at` | `TIMESTAMPTZ` | | |

- **UNIQUE(`household_id`, `category_id`, `period_month`, `scope`)**.
- O semáforo (verde/amarelo/vermelho) é **derivado**: `SUM(transactions.amount)` da categoria no mês ÷ `limit_amount`.

---

## 🎯 Tabelas — Objetivos (MVP)

### 🎯 `goals` — Metas do casal

| Campo | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `household_id` | `UUID` | FK → `households.id`, NOT NULL, INDEX | |
| `title` | `VARCHAR(200)` | NOT NULL | Ex.: "Viagem para a Europa" |
| `target_amount` | `NUMERIC(14,2)` | NOT NULL, CHECK > 0 | Valor-alvo |
| `deadline` | `DATE` | NULL | Prazo (opcional) |
| `scope` | `VARCHAR(12)` | CHECK IN (`shared`,`individual`) DEFAULT `shared` | |
| `owner_user_id` | `UUID` | FK → `users.id`, NULL | Dono, se `individual` |
| `status` | `VARCHAR(20)` | CHECK IN (`in_progress`,`completed`,`cancelled`) DEFAULT `in_progress` | |
| `created_at` / `updated_at` | `TIMESTAMPTZ` | | |

> **`progress` deixou de ser coluna.** O progresso é `SUM(goal_contributions.amount)` — assim você
> ganha de graça "a Ana aportou 60%, o Beto 40%".

### 💵 `goal_contributions` — Aportes (com autoria)

| Campo | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `goal_id` | `UUID` | FK → `goals.id`, NOT NULL, INDEX | |
| `user_id` | `UUID` | FK → `users.id`, NOT NULL | Quem aportou |
| `amount` | `NUMERIC(14,2)` | NOT NULL, CHECK > 0 | |
| `contributed_at` | `TIMESTAMPTZ` | DEFAULT now() | |

---

## ⚖️ Tabelas — Divisão e Acerto (v2 — modelar agora, implementar depois)

### 💰 `member_incomes` — Renda por membro (com vigência)

| Campo | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `household_id` | `UUID` | FK → `households.id`, NOT NULL | |
| `user_id` | `UUID` | FK → `users.id`, NOT NULL | |
| `monthly_income` | `NUMERIC(14,2)` | NOT NULL | Renda mensal declarada |
| `effective_from` | `DATE` | NOT NULL | Vigência (não reescreve o passado quando muda o salário) |

### 🧮 `split_rules` — Regra de divisão reutilizável

| Campo | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `household_id` | `UUID` | FK → `households.id`, NOT NULL | |
| `method` | `VARCHAR(24)` | CHECK IN (`equal`,`income_proportional`,`custom_percent`,`by_category`) | |
| `config` | `JSONB` | NULL | Percentuais/mapa por categoria |
| `is_default` | `BOOLEAN` | DEFAULT `false` | Regra padrão do casal |

### ➗ `transaction_splits` — Quanto cada um deve numa despesa

| Campo | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `transaction_id` | `UUID` | FK → `transactions.id`, NOT NULL, INDEX | |
| `user_id` | `UUID` | FK → `users.id`, NOT NULL | |
| `owed_amount` | `NUMERIC(14,2)` | NOT NULL | Parte devida |

> **Materializado no momento do registro**, nunca recalculado. Um acerto fechado não pode se desfazer
> porque a regra mudou depois — esse é o erro clássico dos apps de divisão.

### 🤝 `settlements` — Acerto de contas entre parceiros

| Campo | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `household_id` | `UUID` | FK → `households.id`, NOT NULL | |
| `from_user_id` | `UUID` | FK → `users.id`, NOT NULL | Quem deve |
| `to_user_id` | `UUID` | FK → `users.id`, NOT NULL | Quem recebe |
| `amount` | `NUMERIC(14,2)` | NOT NULL, CHECK > 0 | Saldo líquido |
| `status` | `VARCHAR(20)` | CHECK IN (`open`,`settled`) | Ex.: liquidar via Pix |
| `settled_at` | `TIMESTAMPTZ` | NULL | |
| `created_at` | `TIMESTAMPTZ` | DEFAULT now() | Snapshot imutável |

---

## 🔗 Relacionamentos (resumo)

```plaintext
users 1 ──< household_members >── 1 households
households 1 ──< invitations
households 1 ──< accounts, categories, transactions, budgets, goals, member_incomes, split_rules, settlements
transactions 1 ──< transaction_splits
goals 1 ──< goal_contributions
transactions >── payer_user_id ── users   (atribuição)
transactions >── category_id ── categories (ON DELETE SET NULL)
```

---

## 🔒 Regras de Integridade e Segurança

- **Isolamento por tenant:** toda query de domínio filtra por `household_id` (injetado pela sessão, nunca pelo cliente). Reforço opcional: PostgreSQL **Row-Level Security** (`SET app.current_household`).
- **ON DELETE:** deletar usuário não apaga o household (o dado é do casal). Categorias removidas → `transactions.category_id` vira NULL.
- **Índices:** `email`; `household_id` em toda tabela de domínio; `occurred_on`; `token_hash`.
- **Precisão:** `NUMERIC(14,2)` + `Decimal` no Python; saldos derivados de ledger append-only.
- **Sync offline:** `idempotency_key` único por household evita duplicação; `updated_at`/`deleted_at` permitem reconciliação por cursor.

---

## 🔄 Migração conceitual (do modelo single-user antigo)

Não há dados a migrar (projeto pré-código). O mapeamento de intenção:

| Antigo (single-user) | Novo (casal) |
|---|---|
| `users` (dono de tudo) | `users` (só acesso) + `households` + `household_members` |
| `metas.user_id` | `goals.household_id` (+ `scope`/`owner_user_id`); progresso → `goal_contributions` |
| `transacoes.user_id` | `transactions.household_id` + `payer_user_id` + `visibility` |
| `categorias.user_id` | `categories.household_id` (NULL = global) |
| colunas em PT (`nome`, `senha_hash`, `descricao`) | inglês (`name`, `password_hash`, `description`) |
| hash bcrypt | Argon2id |

**O truque que faz o pivot custar quase nada:** no `POST /auth/register`, cria-se o household do
usuário **na mesma transação de banco** (household de 1 membro, ele como `owner`). O app funciona
como single-user até o convite ser aceito — sem "usuário órfão sem household".

---

## 🚀 Próximos passos

1. Primeira migration Alembic = **`households` + `users` + `household_members`** (o núcleo do tenant).
2. Seed de categorias globais (`scripts/seed.py`).
3. Migrations incrementais por fase (dinheiro → metas → divisão), ver `07-roadmap.md`.
