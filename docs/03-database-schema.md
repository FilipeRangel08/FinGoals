# 🗄️ Modelo de Banco de Dados — FinGoals

> Documento que descreve a estrutura das tabelas, relacionamentos e regras do banco de dados PostgreSQL utilizado no projeto **FinGoals**.

---

## 📌 Visão Geral

O banco foi modelado seguindo o princípio da **normalização (3FN)** para evitar redundância, garantir integridade referencial e facilitar consultas analíticas no dashboard.

- **SGBD:** PostgreSQL 16
- **ORM:** SQLAlchemy 2.0
- **Migrações:** Alembic
- **Convenção:** `snake_case` para tabelas e colunas

---

## 🧱 Tabelas Principais

### 👤 `users` — Usuários do sistema

| Campo         | Tipo            | Restrições                  | Descrição                         |
|---------------|-----------------|-----------------------------|-----------------------------------|
| `id`          | `UUID`          | PK, NOT NULL                | Identificador único do usuário    |
| `nome`        | `VARCHAR(120)`  | NOT NULL                    | Nome completo                     |
| `email`       | `VARCHAR(160)`  | UNIQUE, NOT NULL, INDEX     | Email único de login              |
| `senha_hash`  | `VARCHAR(255)`  | NOT NULL                    | Hash bcrypt da senha              |
| `criado_em`   | `TIMESTAMP`     | DEFAULT `NOW()`             | Data de criação do registro       |
| `atualizado_em` | `TIMESTAMP`   | DEFAULT `NOW()`             | Data da última atualização        |

---

### 🎯 `metas` — Objetivos financeiros

| Campo         | Tipo            | Restrições                  | Descrição                         |
|---------------|-----------------|-----------------------------|-----------------------------------|
| `id`          | `UUID`          | PK, NOT NULL                | ID da meta                        |
| `user_id`     | `UUID`          | FK → `users.id`, NOT NULL   | Referência ao usuário             |
| `descricao`   | `VARCHAR(200)`  | NOT NULL                    | Descrição da meta                 |
| `valor_alvo`  | `DECIMAL(12,2)` | NOT NULL, CHECK > 0         | Valor que deseja alcançar         |
| `prazo`       | `DATE`          | NOT NULL                    | Prazo limite                      |
| `progresso`   | `DECIMAL(12,2)` | DEFAULT `0`                 | Progresso acumulado               |
| `status`      | `VARCHAR(20)`   | DEFAULT `'em_andamento'`    | Status: `em_andamento` / `concluida` / `cancelada` |
| `criado_em`   | `TIMESTAMP`     | DEFAULT `NOW()`             | Data de criação                   |

---

### 💸 `transacoes` — Receitas e despesas

| Campo          | Tipo            | Restrições                  | Descrição                         |
|----------------|-----------------|-----------------------------|-----------------------------------|
| `id`           | `UUID`          | PK, NOT NULL                | ID da transação                   |
| `user_id`      | `UUID`          | FK → `users.id`, NOT NULL   | Referência ao usuário             |
| `tipo`         | `VARCHAR(10)`   | NOT NULL, CHECK IN ('income','expense') | Receita ou despesa     |
| `valor`        | `DECIMAL(12,2)` | NOT NULL, CHECK > 0         | Valor da transação                |
| `categoria_id` | `UUID`          | FK → `categorias.id`        | Categoria associada               |
| `descricao`    | `VARCHAR(200)`  | NULL                        | Descrição opcional                |
| `data`         | `DATE`          | NOT NULL                    | Data da transação                 |
| `criado_em`    | `TIMESTAMP`     | DEFAULT `NOW()`             | Data de registro no sistema       |

---

### 🏷️ `categorias` — Categorização

| Campo       | Tipo            | Restrições                  | Descrição                         |
|-------------|-----------------|-----------------------------|-----------------------------------|
| `id`        | `UUID`          | PK, NOT NULL                | ID da categoria                   |
| `nome`      | `VARCHAR(80)`   | NOT NULL                    | Nome (ex: Alimentação, Salário)   |
| `tipo`      | `VARCHAR(10)`   | CHECK IN ('income','expense') | Tipo da categoria              |
| `user_id`   | `UUID`          | FK → `users.id`, NULL       | NULL = categoria global do sistema|
| `cor`       | `VARCHAR(7)`    | DEFAULT `'#3B82F6'`         | Cor em hexadecimal (UI)           |

---

## 🔗 Relacionamentos

```plaintext
┌─────────┐         ┌─────────┐
│  users  │ 1 ───< N│  metas  │
└────┬────┘         └─────────┘
     │
     │ 1
     ├────────< N ┌──────────────┐      ┌─────────────┐
     │            │  transacoes  │>N──1 │ categorias  │
     │            └──────────────┘      └─────────────┘
     │
     └────────< N ──────────────────────┘
                  (categorias customizadas)
```

| Relação                          | Cardinalidade | Tipo         |
|----------------------------------|---------------|--------------|
| `users` → `metas`                | 1 : N         | Composição   |
| `users` → `transacoes`           | 1 : N         | Composição   |
| `users` → `categorias`           | 1 : N         | Agregação    |
| `categorias` → `transacoes`      | 1 : N         | Associação   |

---

## 🔒 Regras de Integridade

- ✅ **ON DELETE CASCADE** em `metas` e `transacoes` quando o usuário for deletado
- ✅ **ON DELETE SET NULL** em `transacoes.categoria_id` se a categoria for removida
- ✅ Índices em `email`, `user_id` e `data` para performance de consultas
- ✅ Soft delete pode ser implementado futuramente com coluna `deletado_em`

---

## 🚀 Próximos passos

1. Criar as **migrações iniciais** com Alembic
2. Popular as **categorias padrão** via seed (`scripts/seed.py`)
3. Configurar **backups automáticos** do PostgreSQL em produção
