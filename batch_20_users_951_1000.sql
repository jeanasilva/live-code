-- BATCH 20: Usuários 951-1000 (50,000 posts)
-- Execute este arquivo no DBeaver

-- Configurações de performance
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;
PRAGMA cache_size = 10000;

-- Verificar se a tabela de números existe, se não criar
CREATE TEMPORARY TABLE IF NOT EXISTS temp_numbers AS
WITH RECURSIVE number_series(x) AS (
    SELECT 1
    UNION ALL
    SELECT x + 1 FROM number_series WHERE x <= 1000
)
SELECT x FROM number_series;

-- Inserir posts para usuários 951 a 1000
BEGIN TRANSACTION;

INSERT INTO posts (title, content, user_id, created_at, updated_at)
SELECT 
    'Post #' || ((u.x - 1) * 1000 + p.x) || ' - ' || CASE 
        WHEN p.x % 10 = 1 THEN 'Tech News'
        WHEN p.x % 10 = 2 THEN 'Tutorial'
        WHEN p.x % 10 = 3 THEN 'Review'
        WHEN p.x % 10 = 4 THEN 'Opinion'
        WHEN p.x % 10 = 5 THEN 'Guide'
        WHEN p.x % 10 = 6 THEN 'Tips'
        WHEN p.x % 10 = 7 THEN 'News'
        WHEN p.x % 10 = 8 THEN 'Update'
        WHEN p.x % 10 = 9 THEN 'Discussion'
        ELSE 'General'
    END as title,
    
    'Content for post #' || ((u.x - 1) * 1000 + p.x) || '. ' ||
    CASE p.x % 5
        WHEN 0 THEN 'Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris.'
        WHEN 1 THEN 'Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur. Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est laborum.'
        WHEN 2 THEN 'Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium doloremque laudantium, totam rem aperiam, eaque ipsa quae ab illo inventore veritatis et quasi architecto beatae vitae dicta sunt.'
        WHEN 3 THEN 'At vero eos et accusamus et iusto odio dignissimos ducimus qui blanditiis praesentium voluptatum deleniti atque corrupti quos dolores et quas molestias excepturi sint occaecati cupiditate non provident.'
        ELSE 'Nemo enim ipsam voluptatem quia voluptas sit aspernatur aut odit aut fugit, sed quia consequuntur magni dolores eos qui ratione voluptatem sequi nesciunt. Neque porro quisquam est, qui dolorem ipsum.'
    END as content,
    
    u.x as user_id,
    datetime('now', '-' || (RANDOM() % 365) || ' days', '-' || (RANDOM() % 24) || ' hours') as created_at,
    datetime('now', '-' || (RANDOM() % 60) || ' days', '-' || (RANDOM() % 24) || ' hours') as updated_at
FROM 
    (SELECT x FROM temp_numbers WHERE x BETWEEN 951 AND 1000) u
CROSS JOIN 
    temp_numbers p;

COMMIT;

-- Verificar progresso
SELECT 'Batch 20 completo. Total de posts na tabela: ' || COUNT(*) FROM posts;
SELECT 'Posts inseridos neste batch: ' || COUNT(*) FROM posts WHERE user_id BETWEEN 951 AND 1000;
