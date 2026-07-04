# FinGoals — Roadmap do Projeto (Casais)

> Documento vivo. Atualizar a cada fase concluída.
> Cada fase é pensada também como um post de *build in public* no LinkedIn.

---

## Visão Geral

O FinGoals é um PWA **offline-first de finanças para casais**. A fundação e o multi-tenancy
(cada casal = um `household`) entram desde o dia 1 — nada de features financeiras antes da
autorização por household estar funcionando.

**Status atual:** Fases 0 e 1 concluídas; Fase 2 em andamento (auth core pronto, convites pendentes).

Princípios que guiam a ordem:
- **Household desde a primeira migration** (não adicionar `household_id` depois).
- **Nada de tempo real por socket antes de auth + household + transações rodarem.**
- **Entrada manual no MVP** (sem Open Finance).

---

## Fase 0 — Saneamento da dívida técnica ✅ [CONCLUÍDA]

- [x] Python 3.12 (`requires-python`, ruff `target-version`, mypy)
- [x] `python-jose` → **PyJWT**; `passlib[bcrypt]` → **pwdlib[argon2]** (Argon2id)
- [x] Remover `BCRYPT_ROUNDS`; `ACCESS_TOKEN_EXPIRE_MINUTES` = 15 (código)
- [x] Corrigir drivers: `database_url_async` (`+asyncpg`) e `database_url_sync` (`+psycopg`)
- [x] `.env.example` reescrito para bater com `config.py`
- [x] Docs alinhadas: inglês no código/banco/API, estrutura feature-first, frontend Vite+PWA
- [ ] Atualizar o `.env` real a partir do novo `.env.example` (tarefa manual do dono)

---

## Fase 1 — Fundação executável [PRÓXIMA]

Objetivo: a API sobe e responde `/health` ponta a ponta.

- [ ] `app/core/database.py` — `create_async_engine` + `async_sessionmaker` + dependency `get_db()`
- [ ] `app/core/base.py` — `Base(DeclarativeBase)` + mixins (`id` UUID, `created_at`, `updated_at`) + `HouseholdScopedMixin` (`household_id` + índice) + soft delete
- [ ] Alembic configurado com **driver síncrono** (`database_url_sync`) e `Base.metadata`
- [ ] **Primeira migration = `households` + `users` + `household_members`** (o núcleo do tenant)
- [ ] `app/main.py` — FastAPI + `lifespan` + CORS + router `/api/v1`
- [ ] `GET /health` — `SELECT 1` no Postgres + `PING` no Redis

---

## Fase 2 — Autenticação + núcleo do casal [EM ANDAMENTO]

Auth core (2a) — **concluído**:
- [x] Hash Argon2id (pwdlib) + JWT (PyJWT): access 15min / refresh 7d
- [x] `POST /auth/register` — **cria o household na mesma transação** (usuário vira `owner`)
- [x] `POST /auth/login`, `POST /auth/refresh` (rotação single-use via Redis), `POST /auth/logout`, `GET /auth/me`
- [x] Dependencies `get_current_user` + `get_current_household` (household validado no banco, não no claim) → `GET /households/me`
- [x] Handler global de exceções de domínio (camadas separadas)
- [x] Infra de teste: banco `fingoals_test` + Redis DB 1 isolados; testes E2E de auth + isolamento multi-tenant

Convites (2b) — **pendente**:
- [ ] Tabela `invitations` + migration
- [ ] `POST /households/invite` + aceite (`fastapi-mail`, token com hash e expiração)
- [ ] Formação do casal: aceitar convite move o parceiro para o household (regra de 2 membros ativos)
- [ ] (opcional) Row-Level Security no Postgres como defesa em profundidade

---

## Fase 3 — Dinheiro compartilhado [PLANEJADA]

- [ ] Models/CRUD: `accounts`, `categories` (+ seed de globais)
- [ ] `transactions` com `visibility` (shared|private), `payer_user_id`, `account_id`
- [ ] Dinheiro com `Decimal`/`NUMERIC(14,2)`; `idempotency_key` para sync offline
- [ ] `budgets` (envelopes) + cálculo do semáforo (verde/amarelo/vermelho)
- [ ] Filtros (data, categoria, tipo, visibilidade), paginação, agregações
- [ ] **Frontend usa "quase tempo real"**: TanStack Query (`refetchOnWindowFocus` + polling) + toast — sem socket

---

## Fase 4 — Objetivos conjuntos + painel [PLANEJADA]

- [ ] `goals` (shared|individual) + `goal_contributions` com autoria
- [ ] Progresso derivado dos aportes + projeção ("nesse ritmo, chegam em set/2026")
- [ ] Dashboard de transparência com número-herói: **"sobra do casal este mês"**
- [ ] Gráficos: distribuição por categoria, evolução mensal (cache Redis nas queries pesadas)

---

## Fase 5 — O ritual: reunião financeira guiada (money date) [PLANEJADA]

- [ ] Roteiro mensal que lê fechamento do mês, metas e gastos atípicos
- [ ] Registro das decisões do casal (texto) + histórico
- [ ] É a **feature-assinatura** do FinGoals — o diferencial de portfólio

---

## Fase 6 — Tempo real por push (pós-MVP dedicada) [PLANEJADA]

- [ ] Push servidor→cliente das movimentações via **SSE (Server-Sent Events) + Redis Pub/Sub**
- [ ] Notificação in-app instantânea quando o parceiro lança algo
- [ ] (opcional) **Web Push (VAPID)** para notificação com o app fechado

---

## Fase 7+ — Justiça e antecipação (v2) [BACKLOG]

- [ ] `member_incomes` + `split_rules` + `transaction_splits` (proporcional à renda, regra dos 25%)
- [ ] `settlements` com liquidação via Pix
- [ ] Check "podemos gastar isso?" (decisão pré-gasto, com opção de pedir opinião ao parceiro)
- [ ] Alertas proativos (estouro, meta em risco, gasto atípico) via worker
- [ ] Reserva de emergência do casal
- [ ] **Breakup flow** limpo (cada um leva seus dados privados + acerto final)

---

## Trilha Frontend (paralela, a partir da Fase 2)

- [ ] React + Vite + TypeScript + TailwindCSS
- [ ] PWA offline-first com `vite-plugin-pwa` (Workbox) — instalável, mobile-first
- [ ] Dados locais em IndexedDB + camada de sync (IDs UUID no cliente, escrita idempotente)
- [ ] TanStack Query para estado de servidor; boa usabilidade também no desktop

---

## Fase Infra/Deploy — [BACKLOG]

- [ ] Dockerfiles de produção (back + front) + Compose de produção
- [ ] Banco gerenciado (Railway/Supabase), domínio + SSL
- [ ] CI/CD (GitHub Actions: lint + testes no PR; build/deploy)
- [ ] Observabilidade: logging estruturado, Sentry, health checks
- [ ] **Rate limiting** em `/auth/login|refresh|register` (slowapi/limits com backend Redis) — configs já existem em `config.py`, falta ligar. Hardening pré-produção.

---

## Progresso Geral

| Fase | Status |
|------|--------|
| 0 — Dívida técnica | ✅ Concluída |
| 1 — Fundação executável | Próxima |
| 2 — Auth + casal | Planejada |
| 3 — Dinheiro compartilhado | Planejada |
| 4 — Objetivos + painel | Planejada |
| 5 — Reunião guiada | Planejada |
| 6 — Tempo real (push) | Planejada |
| 7+ — Divisão/acerto (v2) | Backlog |

---

## Convenções de Status

- **CONCLUÍDA** — finalizada e testada
- **PRÓXIMA** — a próxima a iniciar
- **PLANEJADA** — escopo definido
- **BACKLOG** — ideia registrada, sem prazo
