# 🧭 Progresso da Documentação — FinGoals

> Arquivo de controle pra acompanhar o que já foi criado e o que falta.  
> Atualizar sempre que concluir uma etapa.

---

## 📊 Status Geral

**Etapa atual:** 1 — Documentação Base  
**Progresso:** 4/8 arquivos concluídos (50%)  
**Última atualização:** 11/05/2026

---

## ✅ ETAPA 1 — Documentação Base (`/docs`)

| # | Arquivo | Status | Data |
|---|---------|--------|------|
| 0 | `README.md` (raiz) | ✅ Concluído | 11/05/2026 |
| 1 | `docs/00-overview.md` | ✅ Concluído | 11/05/2026 |
| 2 | `docs/01-architecture.md` | ✅ Concluído | 11/05/2026 |
| 3 | `docs/02-tech-stack.md` | ✅ Concluído | 11/05/2026 |
| 4 | `docs/03-database-schema.md` | ✅ Concluído | 11/05/2026 |
| 5 | `docs/04-api-endpoints.md` | ✅ Concluído | 11/05/2026 |
| 6 | `docs/05-folder-structure.md` | ✅ Concluído | 11/05/2026 |
| 7 | `docs/06-setup.md` | ⏳ Pendente | — |
| 8 | `docs/07-roadmap.md` | ⏳ Pendente | — |
| 9 | `.gitignore` | ⏳ Pendente | — |

---

## 🔜 PRÓXIMAS ETAPAS (Visão Macro)

### ETAPA 2 — Setup do Ambiente

- [ ] Instalar Python 3.12, Node.js, PostgreSQL
- [ ] Configurar Git e GitHub
- [ ] Criar repositório remoto
- [ ] Estruturar pastas do projeto
- [ ] Criar ambiente virtual Python (`venv`)
- [ ] Inicializar projeto React com Vite

### ETAPA 3 — Backend (FastAPI)

- [ ] Configurar FastAPI + SQLAlchemy
- [ ] Criar models (User, Transaction, Goal, Category)
- [ ] Migrations com Alembic
- [ ] Sistema de autenticação JWT
- [ ] Endpoints CRUD de transações
- [ ] Endpoints CRUD de metas
- [ ] Testes com pytest

### ETAPA 4 — Frontend (React)

- [ ] Configurar Tailwind + React Router
- [ ] Telas de Login/Cadastro
- [ ] Dashboard principal
- [ ] Tela de Metas
- [ ] Tela de Transações
- [ ] Integração com API (Axios)

### ETAPA 5 — Integração & Deploy

- [ ] Docker Compose (back + front + db)
- [ ] GitHub Actions (CI/CD)
- [ ] Deploy backend (Railway/Render)
- [ ] Deploy frontend (Vercel)

---

## 📝 Decisões Importantes Tomadas

| Data | Decisão | Motivo |
|------|---------|--------|
| 11/05/2026 | Monolito Modular | Menor complexidade, fácil evolução |
| 11/05/2026 | FastAPI no backend | Performance + docs automáticos |
| 11/05/2026 | React + Vite | Build rápido, mercado atual |
| 11/05/2026 | PostgreSQL | Robusto, relacional, gratuito |

---

## 💡 Ideias Futuras (Backlog)

- [ ] App mobile com React Native
- [ ] Notificações por e-mail (SendGrid)
- [ ] Integração com Open Finance
- [ ] IA pra sugerir cortes de gastos
- [ ] Relatórios PDF mensais

---

## 🐛 Pontos de Atenção

- Lembrar de NÃO commitar arquivo `.env`
- Configurar CORS no FastAPI antes de integrar com frontend
- Definir estratégia de refresh token (JWT)
