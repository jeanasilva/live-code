-- Script completo para popular banco com 1M posts
-- Execute linha por linha ou em blocos no DBeaver

-- 1. CONFIGURAÇÃO INICIAL
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;
PRAGMA cache_size = 10000;
PRAGMA temp_store = MEMORY;

-- 2. LIMPAR DADOS EXISTENTES (OPCIONAL - descomente se necessário)
-- DELETE FROM likes;
-- DELETE FROM posts;  
-- DELETE FROM users;
-- DELETE FROM sqlite_sequence WHERE name IN ('users', 'posts', 'likes');

-- 3. CRIAR TABELA DE NÚMEROS AUXILIAR
DROP TABLE IF EXISTS temp_numbers;
CREATE TEMPORARY TABLE temp_numbers AS
WITH RECURSIVE number_series(x) AS (
    SELECT 1
    UNION ALL
    SELECT x + 1 FROM number_series WHERE x <= 1000
)
SELECT x FROM number_series;

-- 4. INSERIR 1000 USUÁRIOS
INSERT INTO users (username, email, created_at, updated_at)
SELECT 
    'user_' || PRINTF('%04d', x) as username,
    'user' || x || '@example.com' as email,
    datetime('now', '-' || (RANDOM() % 365) || ' days', '-' || (RANDOM() % 24) || ' hours') as created_at,
    datetime('now', '-' || (RANDOM() % 30) || ' days', '-' || (RANDOM() % 24) || ' hours') as updated_at
FROM temp_numbers;

SELECT 'Usuários criados: ' || COUNT(*) FROM users;

-- 5. CRIAR POSTS EM BATCHES (Para performance)
-- Execute cada bloco separadamente para monitorar o progresso

-- BATCH 1: Users 1-50 (50,000 posts)
BEGIN TRANSACTION;
INSERT INTO posts (title, content, user_id, created_at, updated_at)
SELECT 
    'Post #' || ((u.x - 1) * 1000 + p.x) as title,
    'Content for post ' || ((u.x - 1) * 1000 + p.x) || '. Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation.' as content,
    u.x as user_id,
    datetime('now', '-' || (RANDOM() % 180) || ' days', '-' || (RANDOM() % 24) || ' hours') as created_at,
    datetime('now', '-' || (RANDOM() % 30) || ' days', '-' || (RANDOM() % 24) || ' hours') as updated_at
FROM 
    (SELECT x FROM temp_numbers WHERE x BETWEEN 1 AND 50) u
CROSS JOIN 
    temp_numbers p;
COMMIT;

SELECT 'Batch 1 - Posts criados até agora: ' || COUNT(*) FROM posts;
