-- Script SQL para popular o banco com dados em massa
-- Execute este script no DBeaver para criar 1000 usuários com 1000 posts cada

-- Primeiro, vamos limpar os dados existentes (se necessário)
-- DELETE FROM likes;
-- DELETE FROM posts;
-- DELETE FROM users;

-- Reset dos contadores de ID
-- DELETE FROM sqlite_sequence WHERE name IN ('users', 'posts', 'likes');

-- Criar uma tabela temporária para geração de números
CREATE TEMPORARY TABLE IF NOT EXISTS numbers AS
WITH RECURSIVE number_series(x) AS (
    SELECT 1
    UNION ALL
    SELECT x + 1 FROM number_series WHERE x < 1000
)
SELECT x FROM number_series;

-- 1. INSERIR 1000 USUÁRIOS
INSERT INTO users (username, email, created_at, updated_at)
SELECT 
    'user_' || PRINTF('%04d', x) as username,
    'user' || x || '@example.com' as email,
    datetime('now', '-' || (RANDOM() % 365) || ' days', '-' || (RANDOM() % 24) || ' hours') as created_at,
    datetime('now', '-' || (RANDOM() % 30) || ' days', '-' || (RANDOM() % 24) || ' hours') as updated_at
FROM numbers;

-- 2. INSERIR POSTS (1000 posts por usuário = 1,000,000 posts)
-- Vamos fazer isso em batches para não sobrecarregar

-- Batch 1: Usuários 1-100 (100,000 posts)
INSERT INTO posts (title, content, user_id, created_at, updated_at)
SELECT 
    'Post #' || ((u.x - 1) * 1000 + p.x) || ' by ' || 'user_' || PRINTF('%04d', u.x) as title,
    'This is the content of post number ' || ((u.x - 1) * 1000 + p.x) || 
    '. Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat.' as content,
    u.x as user_id,
    datetime('now', '-' || (RANDOM() % 365) || ' days', '-' || (RANDOM() % 24) || ' hours') as created_at,
    datetime('now', '-' || (RANDOM() % 30) || ' days', '-' || (RANDOM() % 24) || ' hours') as updated_at
FROM 
    (SELECT x FROM numbers WHERE x <= 100) u
CROSS JOIN 
    numbers p;

-- Verificar progresso
SELECT 'Batch 1 completo: ' || COUNT(*) || ' posts inseridos' FROM posts;
