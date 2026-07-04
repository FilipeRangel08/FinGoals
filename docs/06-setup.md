# 🚀 Setup do Ambiente — FinGoals

> Guia completo passo a passo para configurar o ambiente de desenvolvimento do **FinGoals** do zero, em qualquer sistema operacional.

---

## 📋 Pré-requisitos

Antes de começar, instale as ferramentas abaixo na sua máquina:

| Ferramenta     | Versão Mínima | Link de Download                       |
|----------------|---------------|----------------------------------------|
| **Python**     | 3.11+         | <https://python.org/downloads>           |
| **Node.js**    | 20.x LTS      | <https://nodejs.org>                     |
| **Git**        | 2.40+         | <https://git-scm.com>                    |
| **Docker**     | 24.x          | <https://docker.com/get-started>         |
| **PostgreSQL** | 16+ (ou Docker) | <https://www.postgresql.org/download/> |
| **VS Code**    | Última        | <https://code.visualstudio.com>          |

### ✅ Verificar instalações

Abra o terminal e execute:

```bash
python --version    # Python 3.11+
node --version      # v20.x.x
npm --version       # 10.x.x
git --version       # 2.40+
docker --version    # 24.x.x
```

Se algum comando não for reconhecido, verifique se a ferramenta foi adicionada ao **PATH** do sistema.

---

## 🔧 Passo 1 — Clonar o Repositório

```bash
# Via HTTPS
git clone https://github.com/seu-usuario/fingoals.git

# Via SSH (recomendado se você já configurou chave SSH)
git clone git@github.com:seu-usuario/fingoals.git

# Entre na pasta
cd fingoals
```

### 💡 Configurando Git pela primeira vez

```bash
git config --global user.name "Filipe Silva"
git config --global user.email "filipe@email.com"
git config --global init.defaultBranch main
git config --global core.autocrlf input    # Linux/Mac
git config --global core.autocrlf true     # Windows
```

---

## 🐳 Passo 2 — Subir os Serviços com Docker

O projeto usa **PostgreSQL** e **Redis** via Docker Compose.

```bash
# Sobe os containers em background
docker-compose up -d

# Verificar se está rodando
docker ps
```

**Saída esperada:**

```
CONTAINER ID   IMAGE            STATUS         PORTS
abc123def456   postgres:16      Up 2 minutes   0.0.0.0:5432->5432/tcp
fed789cba321   redis:7-alpine   Up 2 minutes   0.0.0.0:6379->6379/tcp
```

### 🛠️ Comandos úteis do Docker Compose

```bash
docker-compose up -d              # Inicia em background
docker-compose down               # Para os containers
docker-compose down -v            # Para e remove os volumes (apaga dados!)
docker-compose logs -f            # Ver logs em tempo real
docker-compose logs -f postgres   # Ver logs apenas do postgres
docker-compose restart postgres   # Reiniciar um serviço
docker-compose ps                 # Listar serviços
```

---

## 🔐 Passo 3 — Configurar Variáveis de Ambiente

### Backend (`.env` na raiz do projeto)

> O `config.py` lê o `.env` da **raiz** (`PROJECT_ROOT/.env`), não de `backend/`.

```bash
# na raiz do projeto
cp .env.example .env
```

Edite o `.env` — os nomes DEVEM bater com `backend/app/core/config.py`. Veja o `.env.example`
para o conjunto completo; o essencial:

```env
DATABASE_URL=postgresql://fingoals:fingoals_dev_2026@localhost:5432/fingoals_db
POSTGRES_USER=fingoals
POSTGRES_PASSWORD=fingoals_dev_2026
POSTGRES_DB=fingoals_db

REDIS_PASSWORD=redis_dev_2026
REDIS_URL=redis://:redis_dev_2026@localhost:6379/0

# Gere: python -c "import secrets; print(secrets.token_urlsafe(64))"
SECRET_KEY=troque_por_uma_chave_forte_de_no_minimo_32_caracteres
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7
```

### Frontend (`frontend/.env`)

```bash
cd frontend
cp .env.example .env
```

```env
VITE_API_URL=http://localhost:8000/api/v1
VITE_APP_NAME=FinGoals
```

### 🔑 Gerando uma JWT_SECRET segura

```bash
# Python
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Node.js
node -e "console.log(require('crypto').randomBytes(32).toString('hex'))"

# OpenSSL
openssl rand -hex 32
```

---

## 📦 Passo 4 — Instalar Dependências

### 🐍 Backend (Python)

```bash
cd backend

# Criar ambiente virtual (venv)
python -m venv venv

# Ativar venv
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1

# Windows (CMD):
venv\Scripts\activate.bat

# Linux/Mac:
source venv/bin/activate

# Instalar dependências
pip install --upgrade pip
pip install -r requirements.txt
```

**Como saber se a venv está ativa?** O terminal vai mostrar `(venv)` no início da linha.

### ⚛️ Frontend (Node.js)

```bash
cd frontend

# Instalar dependências
npm install

# Ou usando pnpm (mais rápido!)
npm install -g pnpm
pnpm install
```

---

## 🗄️ Passo 5 — Migrations e Seed do Banco

```bash
cd backend
# Certifique-se de que a venv está ativa

# Aplicar todas as migrations
alembic upgrade head

# Popular o banco com dados iniciais (categorias padrão, etc)
python scripts/seed.py
```

### 📝 Criar nova migration (quando alterar modelos)

```bash
alembic revision --autogenerate -m "add coluna observacao em transacoes"
alembic upgrade head
```

### 🔄 Resetar o banco (cuidado, apaga tudo!)

```bash
alembic downgrade base
alembic upgrade head
python scripts/seed.py
```

---

## ▶️ Passo 6 — Rodar a Aplicação

Abra **3 terminais** separados:

### Terminal 1 — Backend

```bash
cd backend
source venv/bin/activate  # ou .\venv\Scripts\Activate.ps1 no Windows

# Rodar servidor com hot-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

🚀 Backend rodando em: **<http://localhost:8000>**

### Terminal 2 — Frontend

```bash
cd frontend
npm run dev
```

⚛️ Frontend rodando em: **<http://localhost:3000>**

### Terminal 3 — Docker (logs opcionais)

```bash
docker-compose logs -f
```

---

## ✅ Passo 7 — Validar a Instalação

Acesse no navegador e verifique:

| URL                                    | O que deve aparecer            |
|----------------------------------------|--------------------------------|
| <http://localhost:5173>                  | Frontend React + Vite (PWA)    |
| <http://localhost:8000>                  | `{"status": "ok"}`             |
| <http://localhost:8000/docs>             | Swagger UI (FastAPI)           |
| <http://localhost:8000/redoc>            | Redoc (API docs)               |
| <http://localhost:8000/health>           | Health check da API            |

### 🧪 Testar a API com cURL

```bash
# Health check
curl http://localhost:8000/health

# Criar usuário
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"nome":"Filipe","email":"filipe@email.com","senha":"123456"}'
```

---

## 🧰 Passo 8 — Extensões VS Code Recomendadas

Cole o comando abaixo no VS Code (`Ctrl+Shift+P` → "Show Running Extensions"):

```bash
# Instalar via terminal
code --install-extension ms-python.python
code --install-extension ms-python.vscode-pylance
code --install-extension charliermarsh.ruff
code --install-extension dbaeumer.vscode-eslint
code --install-extension esbenp.prettier-vscode
code --install-extension bradlc.vscode-tailwindcss
code --install-extension eamodio.gitlens
code --install-extension usernamehw.errorlens
code --install-extension PKief.material-icon-theme
code --install-extension GitHub.copilot
code --install-extension ms-azuretools.vscode-docker
code --install-extension humao.rest-client
```

### 🎨 Configurações recomendadas (`.vscode/settings.json`)

```json
{
  "editor.formatOnSave": true,
  "editor.defaultFormatter": "esbenp.prettier-vscode",
  "editor.codeActionsOnSave": {
    "source.fixAll.eslint": "explicit",
    "source.organizeImports": "explicit"
  },
  "[python]": {
    "editor.defaultFormatter": "charliermarsh.ruff",
    "editor.tabSize": 4
  },
  "[typescript]": {
    "editor.tabSize": 2
  },
  "files.eol": "\n",
  "files.insertFinalNewline": true,
  "files.trimTrailingWhitespace": true
}
```

---

## ⌨️ Atalhos Essenciais do VS Code

| Atalho                 | Ação                                |
|------------------------|-------------------------------------|
| `Ctrl + P`             | Buscar arquivo rapidamente          |
| `Ctrl + Shift + P`     | Command Palette (paleta de comandos)|
| `Ctrl + \``            | Abrir/fechar terminal               |
| `Ctrl + B`             | Toggle sidebar                      |
| `Ctrl + D`             | Selecionar próxima ocorrência       |
| `Ctrl + Shift + L`     | Selecionar todas as ocorrências     |
| `Alt + ↑/↓`            | Mover linha para cima/baixo         |
| `Shift + Alt + ↓`      | Duplicar linha                      |
| `Ctrl + /`             | Comentar/descomentar linha          |
| `Ctrl + Shift + K`     | Deletar linha                       |
| `F2`                   | Renomear símbolo em todo projeto    |
| `Ctrl + .`             | Quick fix (sugestões automáticas)   |
| `Ctrl + Shift + F`     | Buscar em todos os arquivos         |
| `Ctrl + G`             | Ir para linha específica            |
| `Ctrl + Shift + O`     | Ir para símbolo no arquivo          |
| `F12`                  | Ir para definição                   |
| `Alt + ←/→`            | Navegar histórico (voltar/avançar)  |

---

## 🐛 Troubleshooting — Problemas Comuns

### ❌ "Port 5432 already in use"

Significa que já existe um PostgreSQL rodando localmente.

```bash
# Windows
netstat -ano | findstr :5432
taskkill /PID <PID> /F

# Linux/Mac
lsof -i :5432
kill -9 <PID>
```

### ❌ "Cannot connect to database"

```bash
# Verifique se o Docker está rodando
docker ps

# Reinicie o container
docker-compose restart postgres

# Veja os logs
docker-compose logs postgres
```

### ❌ "ModuleNotFoundError" no Python

```bash
# Verifique se a venv está ativa
which python   # Linux/Mac
where python   # Windows

# Deve apontar para .../venv/bin/python

# Reinstale as dependências
# 1️⃣ Instalar o uv (uma vez só, globalmente)
pip install uv

# 2️⃣ Entrar na pasta do backend
cd backend

# 3️⃣ Criar venv e instalar tudo
uv venv                              # Cria .venv automaticamente
source .venv/bin/activate            # Linux/Mac
# .venv\Scripts\activate             # Windows

# 4️⃣ Instalar dependências (prod + dev + test)
uv sync --all-extras

# OU apenas produção:
uv sync

# OU prod + dev:
uv sync --extra dev

```

### ❌ PowerShell bloqueia scripts no Windows

```powershell
# Execute como Administrador:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### ❌ "EACCES: permission denied" no npm (Linux/Mac)

```bash
# Não use sudo com npm! Configure um diretório próprio:
mkdir ~/.npm-global
npm config set prefix '~/.npm-global'
echo 'export PATH=~/.npm-global/bin:$PATH' >> ~/.bashrc
source ~/.bashrc
```

### ❌ Frontend não conecta com Backend (CORS)

Verifique se `CORS_ORIGINS` no `.env` do backend inclui `http://localhost:3000`:

```env
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

---

## 🎯 Próximos Passos

Agora que o ambiente está rodando:

1. ✅ Faça seu primeiro commit:

   ```bash
   git add .
   git commit -m "chore: setup inicial do ambiente"
   ```

2. ✅ Crie uma branch para sua feature:

   ```bash
   git checkout -b feature/minha-primeira-feature
   ```

3. ✅ Leia toda a documentação em `docs/`

4. ✅ Explore o código em `backend/app/modules/`

5. ✅ Teste a API via Swagger: <http://localhost:8000/docs>

---

## 💡 Dicas do Dev

### 🐍 Use `pyenv` para gerenciar versões do Python

```bash
# Instalar pyenv (Linux/Mac)
curl https://pyenv.run | bash

# Instalar versão específica
pyenv install 3.11.7
pyenv local 3.11.7   # Define versão para o projeto atual
```

### 📦 Use `nvm` para gerenciar versões do Node

```bash
# Linux/Mac
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.7/install.sh | bash

# Windows: use nvm-windows
# https://github.com/coreybutler/nvm-windows

nvm install 20
nvm use 20
nvm alias default 20
```

### 🎨 Use `.editorconfig` para padronizar entre IDEs

Já vem no projeto! Funciona em VS Code, IntelliJ, Sublime, Vim, etc. Garante que todos os devs usem a mesma indentação e charset.

### 🚀 Crie aliases no terminal para acelerar

Adicione no seu `.bashrc`, `.zshrc` ou `$PROFILE` (PowerShell):

```bash
# Aliases úteis
alias dc="docker-compose"
alias dcu="docker-compose up -d"
alias dcd="docker-compose down"
alias dcl="docker-compose logs -f"
alias gs="git status"
alias gp="git pull"
alias gc="git commit -m"
alias venv="source venv/bin/activate"
```

---

## 📚 Referências

- [Documentação FastAPI](https://fastapi.tiangolo.com/)
- [Documentação Vite](https://vitejs.dev/) · [vite-plugin-pwa](https://vite-pwa-org.netlify.app/)
- [Docker Compose](https://docs.docker.com/compose/)
- [Alembic Migrations](https://alembic.sqlalchemy.org/)
- [Conventional Commits](https://www.conventionalcommits.org/)

---

> 🎉 **Pronto!** Se você chegou até aqui com tudo funcionando, parabéns! Seu ambiente está configurado e você está pronto para começar a desenvolver o FinGoals. Qualquer dúvida, consulte os outros documentos em `docs/` ou abra uma issue no GitHub.
