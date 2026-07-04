# 🌐 API Endpoints — FinGoals

> ⚠️ **Documento desatualizado (pré-pivot).** Descreve a API single-user antiga, com rotas em
> português (`/metas`, `/transacoes`) e sem household/convites. Será **reescrito na Fase 2 (auth)**
> para o modelo de casal: rotas em inglês (`/households`, `/invitations`, `/transactions` com
> `visibility`/`payer`), escopo por household e paginação. Use como referência histórica até lá.

> Documentação dos endpoints da API REST do **FinGoals**, incluindo métodos, payloads, respostas e códigos de status.

---

## 📌 Informações Gerais

- **Base URL (dev):** `http://localhost:8000/api/v1`
- **Base URL (prod):** `https://api.fingoals.com/v1`
- **Formato:** JSON (UTF-8)
- **Autenticação:** Bearer Token (JWT)
- **Documentação interativa:** `http://localhost:8000/docs` (Swagger UI)
- **Redoc:** `http://localhost:8000/redoc`

---

## 🔐 Autenticação

Todas as rotas protegidas exigem o header:

```http
Authorization: Bearer <seu_token_jwt>
```

O token é obtido via `POST /auth/login` e tem validade padrão de **7 dias**.

---

## 📋 Padrão de Respostas

### ✅ Sucesso

```json
{
  "success": true,
  "data": { ... },
  "message": "Operação realizada com sucesso"
}
```

### ❌ Erro

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "O campo email é inválido",
    "details": [
      { "field": "email", "issue": "formato inválido" }
    ]
  }
}
```

### 📊 HTTP Status Codes

| Código | Significado            | Quando ocorre                    |
|--------|------------------------|----------------------------------|
| `200`  | OK                     | GET/PUT bem-sucedido             |
| `201`  | Created                | POST criou recurso               |
| `204`  | No Content             | DELETE bem-sucedido              |
| `400`  | Bad Request            | Dados malformados                |
| `401`  | Unauthorized           | Token ausente ou inválido        |
| `403`  | Forbidden              | Sem permissão                    |
| `404`  | Not Found              | Recurso não encontrado           |
| `422`  | Unprocessable Entity   | Validação falhou                 |
| `429`  | Too Many Requests      | Rate limit excedido              |
| `500`  | Internal Server Error  | Erro no servidor                 |

---

## 🔑 AUTH — Autenticação

### `POST /auth/register`

Cria um novo usuário no sistema.

**Body:**

```json
{
  "nome": "Filipe Silva",
  "email": "filipe@email.com",
  "senha": "SenhaForte@123"
}
```

**Response `201 Created`:**

```json
{
  "success": true,
  "data": {
    "user": {
      "id": "uuid-v4",
      "nome": "Filipe Silva",
      "email": "filipe@email.com"
    },
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6..."
  }
}
```

---

### `POST /auth/login`

Autentica usuário existente.

**Body:**

```json
{
  "email": "filipe@email.com",
  "senha": "SenhaForte@123"
}
```

**Response `200 OK`:**

```json
{
  "success": true,
  "data": {
    "token": "eyJhbGciOiJIUzI1...",
    "expires_in": "7d",
    "user": { "id": "...", "nome": "Filipe", "email": "..." }
  }
}
```

---

### `POST /auth/refresh` 🔒

Renova o token JWT antes que expire.

### `POST /auth/logout` 🔒

Invalida o token atual (adiciona à blacklist do Redis).

---

## 👤 USERS — Usuários

### `GET /users/me` 🔒

Retorna dados do usuário autenticado.

**Response `200`:**

```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "nome": "Filipe",
    "email": "filipe@email.com",
    "criado_em": "2026-01-15T10:30:00Z"
  }
}
```

---

### `PUT /users/me` 🔒

Atualiza dados do próprio perfil.

**Body:**

```json
{
  "nome": "Filipe Santos",
  "email": "novo@email.com"
}
```

---

### `DELETE /users/me` 🔒

Remove a conta do usuário (cascade nas metas e transações).

---

## 🎯 METAS — Objetivos Financeiros

### `GET /metas` 🔒

Lista todas as metas do usuário autenticado.

**Query Params:**

- `status` — `em_andamento` | `concluida` | `cancelada`
- `page` (default: 1)
- `limit` (default: 10)

**Exemplo:**

```http
GET /metas?status=em_andamento&page=1&limit=10
```

**Response `200`:**

```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": "uuid",
        "descricao": "Viagem para Europa",
        "valor_alvo": 15000.00,
        "progresso": 4500.00,
        "porcentagem": 30.0,
        "prazo": "2026-12-31",
        "status": "em_andamento"
      }
    ],
    "pagination": {
      "page": 1,
      "limit": 10,
      "total": 5
    }
  }
}
```

---

### `POST /metas` 🔒

Cria uma nova meta.

**Body:**

```json
{
  "descricao": "Comprar notebook",
  "valor_alvo": 5000.00,
  "prazo": "2026-08-30"
}
```

---

### `GET /metas/:id` 🔒

Busca meta específica por ID.

### `PUT /metas/:id` 🔒

Atualiza meta existente.

### `PATCH /metas/:id/progresso` 🔒

Adiciona valor ao progresso da meta.

**Body:**

```json
{
  "valor": 500.00
}
```

### `DELETE /metas/:id` 🔒

Remove meta.

---

## 💸 TRANSAÇÕES — Receitas e Despesas

### `GET /transacoes` 🔒

Lista transações com filtros.

**Query Params:**

- `tipo` — `income` | `expense`
- `categoria_id` — UUID
- `data_inicio` — `YYYY-MM-DD`
- `data_fim` — `YYYY-MM-DD`
- `page`, `limit`

**Exemplo:**

```http
GET /transacoes?tipo=expense&data_inicio=2026-05-01&data_fim=2026-05-31
```

---

### `POST /transacoes` 🔒

Registra uma nova transação.

**Body:**

```json
{
  "tipo": "expense",
  "valor": 89.90,
  "categoria_id": "uuid-categoria",
  "descricao": "Almoço no restaurante",
  "data": "2026-05-11"
}
```

**Response `201`:**

```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "tipo": "expense",
    "valor": 89.90,
    "descricao": "Almoço no restaurante",
    "data": "2026-05-11"
  }
}
```

---

### `GET /transacoes/:id` 🔒

Detalhes de uma transação.

### `PUT /transacoes/:id` 🔒

Atualiza transação.

### `DELETE /transacoes/:id` 🔒

Remove transação.

---

## 🏷️ CATEGORIAS

### `GET /categorias` 🔒

Lista todas as categorias (globais + customizadas do usuário).

**Query Params:**

- `tipo` — `income` | `expense`

### `POST /categorias` 🔒

Cria categoria customizada.

**Body:**

```json
{
  "nome": "Streaming",
  "tipo": "expense",
  "cor": "#E50914"
}
```

### `PUT /categorias/:id` 🔒

Atualiza categoria (apenas customizadas).

### `DELETE /categorias/:id` 🔒

Remove categoria customizada.

---

## 📊 DASHBOARD — Relatórios

### `GET /dashboard/resumo` 🔒

Retorna resumo financeiro do mês atual.

**Response `200`:**

```json
{
  "success": true,
  "data": {
    "saldo": 2350.00,
    "receitas": 5000.00,
    "despesas": 2650.00,
    "metas_ativas": 3,
    "metas_concluidas": 1,
    "economia_percentual": 47.0
  }
}
```

---

### `GET /dashboard/grafico-categorias` 🔒

Dados para gráfico de pizza por categoria.

**Query Params:**

- `mes` (default: mês atual)
- `ano` (default: ano atual)

**Response:**

```json
{
  "success": true,
  "data": [
    { "categoria": "Alimentação", "valor": 850.00, "cor": "#F59E0B" },
    { "categoria": "Transporte", "valor": 420.00, "cor": "#3B82F6" }
  ]
}
```

---

### `GET /dashboard/evolucao` 🔒

Gráfico de evolução mensal (últimos 6 meses).

**Response:**

```json
{
  "success": true,
  "data": [
    { "mes": "2026-01", "receitas": 5000, "despesas": 3200 },
    { "mes": "2026-02", "receitas": 5200, "despesas": 2900 }
  ]
}
```

---

## 🔒 Legenda

- 🔒 = Rota protegida (precisa de JWT)
- 👑 = Rota exclusiva de admin (futuro)

---

## 🧪 Testando com cURL

```bash
# Registro
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"nome":"Filipe","email":"filipe@email.com","senha":"123456"}'

# Login
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"filipe@email.com","senha":"123456"}' \
  | jq -r '.data.token')

# Criar meta (autenticado)
curl -X POST http://localhost:8000/api/v1/metas \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"descricao":"Viagem","valor_alvo":10000,"prazo":"2026-12-31"}'
```

---

## ⚡ Rate Limiting

| Endpoint            | Limite             |
|---------------------|--------------------|
| `/auth/login`       | 5 req / minuto     |
| `/auth/register`    | 3 req / minuto     |
| Demais rotas        | 100 req / minuto   |

Headers de resposta:

```http
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 87
X-RateLimit-Reset: 1715443200
```

---

## 💡 Dica do Dev

> **Use o Swagger UI** (`/docs`) durante o desenvolvimento — você pode testar endpoints direto no navegador, com autenticação JWT inclusa. É o melhor amigo do dev backend! 🚀
