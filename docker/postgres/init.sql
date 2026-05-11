-- ============================================
-- 🗄️ Script de inicialização do PostgreSQL
-- ============================================
-- Esse script roda automaticamente na PRIMEIRA vez
-- que o container do Postgres é criado.
-- ============================================

-- Habilita extensão para gerar UUIDs (vamos usar como ID)
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Habilita extensão para busca textual avançada (futuro)
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Habilita extensão para remover acentos em buscas (futuro)
CREATE EXTENSION IF NOT EXISTS "unaccent";

-- Configura timezone padrão
SET TIME ZONE 'America/Sao_Paulo';

-- Log de inicialização
DO $$
BEGIN RAISE NOTICE '✅ FinGoals DB inicializado com sucesso!'; END
$$;
