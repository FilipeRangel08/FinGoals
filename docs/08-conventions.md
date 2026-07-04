# FinGoals — Convenções de Desenvolvimento

> Documento de referência para manter consistência ao longo de todo o projeto.
> Toda decisão de padrão deve ser registrada aqui.

---

## 1. Estrutura de Pastas (Backend)

Padrão adotado: **feature-first** (agrupar por funcionalidade, não por tipo de arquivo).

```
backend/
├── app/
│   ├── core/                 # config, database, base, security, logger
│   ├── modules/              # uma pasta por feature
│   │   ├── auth/             # router, service, schemas, dependencies
│   │   ├── households/       # + models
│   │   ├── invitations/
│   │   ├── transactions/
│   │   ├── budgets/
│   │   ├── goals/
│   │   └── dashboard/
│   ├── shared/               # exceptions, pagination, responses, utils
│   ├── infra/                # redis_client, mail, storage
│   └── main.py               # entrypoint FastAPI
├── alembic/                  # migrations
├── tests/                    # testes automatizados
├── .env / .env.example
└── pyproject.toml
```

**Princípio:** cada feature reúne suas próprias camadas (`router → service → repository → model`),
e o domínio de casal cresce por feature. Dentro de um módulo:

- **router** recebe HTTP, valida entrada (schemas) e chama o service.
- **service** executa a regra de negócio.
- **repository** conversa com o banco — **sempre filtrando por `household_id` da sessão**.
- **models/schemas** representam tabela (SQLAlchemy) e DTOs (Pydantic).

---

## 2. Nomenclatura

**Idioma:** código, banco de dados e API em **inglês** (`user`, `password_hash`, `transaction`,
`amount`, `household`); português apenas na **UI** (via i18n). Nunca misturar (ex.: `senha_hash` com
enum `income/expense`).

### Python

| Elemento              | Convenção        | Exemplo          |
| --------------------- | ---------------- | ---------------- |
| Arquivos e módulos    | snake_case       | `user_service.py` |
| Classes               | PascalCase       | `UserService`    |
| Funções e variáveis   | snake_case       | `get_user_by_id` |
| Constantes            | UPPER_SNAKE_CASE | `MAX_RETRIES`    |
| Privado               | `_prefixo`       | `_internal_method` |
| Modelos SQLAlchemy    | PascalCase singular | `User`, `Transaction` |
| Tabelas no banco      | snake_case plural | `users`, `transactions` |

### Endpoints REST

| Operação                  | Método | Path            |
| ------------------------- | ------ | --------------- |
| Listar                    | GET    | `/users`        |
| Detalhar                  | GET    | `/users/{id}`   |
| Criar                     | POST   | `/users`        |
| Atualizar (completo)      | PUT    | `/users/{id}`   |
| Atualizar (parcial)       | PATCH  | `/users/{id}`   |
| Remover                   | DELETE | `/users/{id}`   |

**Regras:**

- Usar substantivos no plural (`/users`, não `/user`).
- Versionar a API (`/api/v1/users`).
- Ações específicas viram sub-recursos quando possível.

---

## 3. Estilo de Código

### Python

- **Type hints obrigatórios** em todas as funções públicas.
- **Docstrings** em funções não triviais (formato Google ou NumPy).
- **Linha máxima:** 100 caracteres.
- **Imports organizados:** stdlib, terceiros, locais (separados por linha em branco).
- **Formatador:** Ruff (substitui Black + isort + flake8).

Exemplo:

```python
from datetime import datetime
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.schemas.user import UserCreate


async def create_user(
    db: AsyncSession,
    data: UserCreate,
) -> User:
    """
    Cria um novo usuário no banco.

    Args:
        db: Sessão assíncrona do banco.
        data: Dados validados de criação.

    Returns:
        Instância do User persistida.
    """
    user = User(**data.model_dump())
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user
```

---

## 4. Git e Versionamento

### Branches

- `main` — código de produção, sempre estável.
- `develop` — branch de integração (opcional, dependendo do fluxo).
- `feature/nome-da-feature` — novas funcionalidades.
- `fix/nome-do-bug` — correções.
- `refactor/nome` — refatorações.
- `docs/nome` — alterações apenas em documentação.
- `chore/nome` — tarefas de manutenção (deps, configs).

### Commits — Conventional Commits

Formato: `tipo(escopo): descrição curta`

Tipos principais:

| Tipo       | Quando usar                              |
| ---------- | ---------------------------------------- |
| `feat`     | Nova funcionalidade                      |
| `fix`      | Correção de bug                          |
| `docs`     | Apenas documentação                      |
| `style`    | Formatação, sem mudança de lógica        |
| `refactor` | Refatoração sem mudar comportamento      |
| `test`     | Adição ou ajuste de testes               |
| `chore`    | Tarefas de build, deps, configs          |
| `perf`     | Melhoria de performance                  |

Exemplos:

```
feat(auth): adiciona endpoint de login com JWT
fix(database): corrige timeout de conexão async
docs(readme): atualiza instruções de setup
refactor(config): extrai validação de CORS para método
chore(deps): atualiza pydantic-settings para 2.6
```

**Regras:**

- Descrição em minúsculo, sem ponto final.
- Imperativo presente ("adiciona", não "adicionado").
- Máximo 72 caracteres na primeira linha.
- Corpo do commit (opcional) explicando o "porquê", não o "o quê".

### Pull Requests

- Título seguindo Conventional Commits.
- Descrição com: contexto, mudanças principais, como testar.
- Referenciar issue se houver (`Closes #123`).
- Squash merge para manter histórico limpo.

---

## 5. Variáveis de Ambiente

- **Nunca** commitar `.env`.
- **Sempre** manter `.env.example` atualizado.
- Nomes em UPPER_SNAKE_CASE.
- Agrupar por contexto no arquivo (App, Database, Auth, etc).
- Valores sensíveis nunca em código, sempre em `.env`.

---

## 6. Banco de Dados

### Migrations

- Toda mudança de schema vira uma migration Alembic.
- Nomes descritivos: `add_users_table`, `add_email_index_to_users`.
- Revisar SQL gerado antes de aplicar.
- Nunca editar migration já aplicada em produção (criar nova).

### Modelos

- Toda tabela tem `id` (UUID preferencialmente).
- Toda tabela tem `created_at` e `updated_at`.
- Foreign keys explícitas com `ondelete` definido.
- Índices em colunas de busca frequente.

---

## 7. Tratamento de Erros

- Usar exceções customizadas em `app/core/exceptions.py`.
- Não vazar detalhes internos em respostas HTTP.
- Logar erros com contexto suficiente para debug.
- Retornar códigos HTTP corretos (400, 401, 403, 404, 409, 422, 500).

---

## 8. Testes

- **Unidade:** lógica isolada (services, utils).
- **Integração:** rotas + banco (com banco de teste).
- **Cobertura mínima:** 70% (objetivo, não regra rígida).
- Nomes descritivos: `test_create_user_with_duplicate_email_returns_409`.
- AAA pattern: Arrange, Act, Assert.

---

## 9. Documentação

- **Código autoexplicativo** é prioridade.
- Comentários explicam **porquê**, não **o quê**.
- README sempre atualizado com instruções de setup.
- Endpoints documentados via FastAPI (OpenAPI automático).
- Decisões arquiteturais relevantes em `docs/decisions/`.

---

## 10. Segurança

- Senhas com **Argon2id** via `pwdlib[argon2]` (nunca MD5, SHA1, ou bcrypt/passlib).
- JWT com **PyJWT** (não `python-jose`): expiração curta (15min access, 7 dias refresh), refresh rotacionado com blacklist de `jti` no Redis.
- **Isolamento multi-tenant:** toda query filtra por `household_id` da sessão; nunca aceitar `household_id` do body/query. Reforço opcional: Row-Level Security no Postgres.
- CORS restrito a domínios conhecidos em produção.
- Rate limiting em endpoints sensíveis.
- Validação rigorosa de entrada (Pydantic).
- SQL injection: prevenido pelo ORM (nunca string concat em queries).

---

## Atualizações deste Documento

Toda nova convenção adotada durante o desenvolvimento deve ser registrada aqui. Se uma decisão muda, documentar a mudança e o motivo, mantendo a rastreabilidade.
