-- BATCH 2: Usuários 101-200 (100,000 posts)
INSERT INTO posts (title, content, user_id, created_at, updated_at)
SELECT 
    'Post #' || ((u.x - 1) * 1000 + p.x) || ' by ' || 'user_' || PRINTF('%04d', u.x) as title,
    'This is the content of post number ' || ((u.x - 1) * 1000 + p.x) || 
    '. Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat.' as content,
    u.x as user_id,
    datetime('now', '-' || (RANDOM() % 365) || ' days', '-' || (RANDOM() % 24) || ' hours') as created_at,
    datetime('now', '-' || (RANDOM() % 30) || ' days', '-' || (RANDOM() % 24) || ' hours') as updated_at
FROM 
    (SELECT x FROM numbers WHERE x BETWEEN 101 AND 200) u
CROSS JOIN 
    numbers p;

-- Verificar progresso
SELECT 'Batch 2 completo. Total de posts: ' || COUNT(*) FROM posts;
