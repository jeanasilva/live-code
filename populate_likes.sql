-- Script para inserir LIKES nos posts
-- Execute após todos os posts estarem criados

-- Configurações de performance
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;
PRAGMA cache_size = 10000;

-- Criar likes aleatórios (média de 50 likes por post)
-- Isso gerará aproximadamente 50 milhões de likes

BEGIN TRANSACTION;

-- Inserir likes em batches para evitar travamento
INSERT INTO likes (user_id, post_id, created_at)
SELECT 
    (RANDOM() % 1000) + 1 as user_id,  -- User aleatório entre 1-1000
    p.id as post_id,
    datetime(p.created_at, '+' || (RANDOM() % 30) || ' days', '+' || (RANDOM() % 24) || ' hours') as created_at
FROM posts p
WHERE (RANDOM() % 100) < 50  -- 50% de chance de ter like
AND rowid <= 100000;  -- Apenas primeiros 100k posts neste batch

COMMIT;

SELECT 'Likes criados até agora: ' || COUNT(*) FROM likes;

-- Para continuar com mais likes, execute blocos similares mudando o WHERE rowid
-- Exemplo para próximo batch:
-- WHERE (RANDOM() % 100) < 50 AND rowid BETWEEN 100001 AND 200000;
