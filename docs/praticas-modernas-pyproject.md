# 🚀 Práticas Modernas com `uv` e `pyproject.toml`

> Este guia descreve como utilizar o `uv`, o gerenciador de pacotes e ambientes Python ultra-rápido, para manter o projeto **FinGoals** seguindo os padrões mais modernos da comunidade.

---

## 🛠️ Instalação do `uv`

O `uv` substitui o `pip`, `virtualenv` e `poetry` com uma única ferramenta escrita em Rust.

```bash
# Instalação via pip (global)
pip install uv

# No macOS/Linux (alternativo)
curl -LsSf https://astral.sh/uv/install.sh | sh

# No Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

---

## 🏗️ Inicialização do Projeto

```bash
# Inicializa um novo projeto (cria pyproject.toml)
uv init fingoals

# Cria o ambiente virtual (.venv)
uv venv

# Ativação do ambiente
# Linux/Mac:
source .venv/bin/activate
# Windows:
.venv\Scripts\activate
```

---

## 📦 Gerenciamento de Dependências

O `uv` gerencia o arquivo `pyproject.toml` e gera um `uv.lock` determinístico.

### Adicionando Pacotes

```bash
# Dependência de produção
uv add fastapi

# Dependência de desenvolvimento
uv add --dev pytest ruff
```

### Removendo e Sincronizando

```bash
# Remove uma dependência
uv remove fastapi

# Sincroniza o ambiente com o pyproject.toml (instala/remove o necessário)
uv sync

# Gera/Atualiza o arquivo de trava (lock file)
uv lock
```

---

## ▶️ Executando Comandos

Sempre use `uv run` para garantir que o comando rode dentro do ambiente virtual correto.

```bash
# Rodar o servidor de desenvolvimento
uv run uvicorn app.main:app --reload

# Rodar scripts Python
uv run python app/main.py

# Rodar testes
uv run pytest

# Rodar o linter/formatter (Ruff)
uv run ruff check .
```

---

## 🔍 Inspeção e Utilidades

```bash
# Lista pacotes instalados
uv pip list

# Mostra detalhes de um pacote específico
uv pip show fastapi

# Visualiza a árvore de dependências (útil para resolver conflitos)
uv tree
```

---

## 🆚 Comparação Rápida: Pip vs `uv`

| Ação | Modo Antigo (pip) | Modo Moderno (`uv`) |
|------|-------------------|---------------------|
| Instalar pacote | `pip install fastapi` | `uv add fastapi` |
| Instalar de arquivo | `pip install -r requirements.txt` | `uv sync` |
| Rodar comando | `python main.py` | `uv run python main.py` |
| Criar venv | `python -m venv venv` | `uv venv` |

---

> 💡 **Dica do Dev:** O `uv` é significativamente mais rápido que o `pip`. Em projetos grandes, a diferença de velocidade na instalação de dependências pode chegar a 10x ou mais!
