# 🏗️ Arquitetura — FinGoals

## Padrão Escolhido: Monolito Modular

### Por que Monolito Modular?

✅ **Vantagens para o nosso caso:**
- Projeto solo/pequeno time → menos complexidade operacional
- Deploy único = menos custo e mais simplicidade
- Modular = preparado para virar microserviços no futuro
- Excelente para aprender boas práticas

❌ **O que evitamos:**
- Microserviços prematuros (overhead desnecessário)
- Monolito espaguete (sem separação de responsabilidades)

## Diagrama de Alto Nível

```mermaid
graph TD
    subgraph "Frontend"
        A[React + Vite]
    end
    
    subgraph "Backend"
        B[FastAPI + Python]
        subgraph "Modules"
            C1[Auth]
            C2[Users]
            C3[Transactions]
            C4[Goals]
            C5[Dashboard]
        end
    end
    
    subgraph "Database"
        D[PostgreSQL]
    end

    A -- "HTTP/JSON (REST)" --> B
    B -- "SQLAlchemy ORM" --> D
    B --- C1
    B --- C2
    B --- C3
    B --- C4
    B --- C5
```

## Camadas do Backend (Clean Architecture simplificada)

`Request → Router → Service → Repository → Database`
*(regras de negócio)*

| Camada | Responsabilidade |
|--------|------------------|
| **Router** | Receber HTTP, validar entrada, retornar resposta |
| **Service** | Regras de negócio (ex: calcular progresso) |
| **Repository** | Acesso ao banco de dados |
| **Model** | Representação das tabelas (SQLAlchemy) |
| **Schema** | Validação de dados (Pydantic) |

## Princípios SOLID aplicados

- **S**ingle Responsibility → cada módulo cuida de UMA coisa
- **O**pen/Closed → fácil adicionar novas features sem quebrar as existentes
- **D**ependency Inversion → services dependem de interfaces, não implementações
