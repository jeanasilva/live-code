-- SCRIPT DE VERIFICAÇÃO E MONITORAMENTO
-- Execute este script a qualquer momento para verificar o progresso

-- 1. ESTATÍSTICAS GERAIS
SELECT '=== ESTATÍSTICAS GERAIS ===' as status;

SELECT 
    'Total de usuários: ' || COUNT(*) as info
FROM users
UNION ALL
SELECT 
    'Total de posts: ' || COUNT(*) as info  
FROM posts
UNION ALL
SELECT 
    'Total de likes: ' || COUNT(*) as info
FROM likes;

-- 2. PROGRESSO DOS POSTS POR USUÁRIO
SELECT '=== PROGRESSO POR USUÁRIO ===' as status;

SELECT 
    'Usuário com mais posts: ' || user_id || ' (' || COUNT(*) || ' posts)' as info
FROM posts 
GROUP BY user_id 
ORDER BY COUNT(*) DESC 
LIMIT 1;

SELECT 
    'Usuário com menos posts: ' || user_id || ' (' || COUNT(*) || ' posts)' as info
FROM posts 
GROUP BY user_id 
ORDER BY COUNT(*) ASC 
LIMIT 1;

-- 3. VERIFICAR USUÁRIOS FALTANDO POSTS
SELECT '=== USUÁRIOS SEM POSTS COMPLETOS ===' as status;

WITH user_post_count AS (
    SELECT 
        u.id as user_id,
        u.username,
        COUNT(p.id) as post_count
    FROM users u
    LEFT JOIN posts p ON u.id = p.user_id
    GROUP BY u.id, u.username
)
SELECT 
    user_id,
    username,
    post_count,
    (1000 - post_count) as posts_faltando
FROM user_post_count 
WHERE post_count < 1000
ORDER BY post_count ASC
LIMIT 10;

-- 4. ÚLTIMO BATCH EXECUTADO
SELECT '=== ÚLTIMO BATCH EXECUTADO ===' as status;

SELECT 
    'Último usuário com 1000 posts: ' || MAX(user_id) as info
FROM (
    SELECT user_id
    FROM posts 
    GROUP BY user_id 
    HAVING COUNT(*) = 1000
);

-- 5. ESTATÍSTICAS DE LIKES
SELECT '=== ESTATÍSTICAS DE LIKES ===' as status;

SELECT 
    'Posts com likes: ' || COUNT(DISTINCT post_id) as info
FROM likes
UNION ALL
SELECT 
    'Usuários que deram likes: ' || COUNT(DISTINCT user_id) as info
FROM likes;

-- 6. PERFORMANCE DO BANCO
SELECT '=== INFORMAÇÕES DO BANCO ===' as status;

SELECT 
    'Tamanho estimado: ' || 
    ROUND((page_count * page_size) / 1024.0 / 1024.0, 2) || ' MB' as info
FROM pragma_page_count(), pragma_page_size();

-- 7. PRÓXIMO BATCH A EXECUTAR
SELECT '=== PRÓXIMO BATCH ===' as status;

WITH max_complete_user AS (
    SELECT MAX(user_id) as last_complete
    FROM (
        SELECT user_id
        FROM posts 
        GROUP BY user_id 
        HAVING COUNT(*) = 1000
    )
)
SELECT 
    CASE 
        WHEN last_complete IS NULL THEN 'Execute batch_01_users_001_050.sql'
        WHEN last_complete < 50 THEN 'Execute batch_01_users_001_050.sql'
        WHEN last_complete < 100 THEN 'Execute batch_02_users_051_100.sql'
        WHEN last_complete < 150 THEN 'Execute batch_03_users_101_150.sql'
        WHEN last_complete < 200 THEN 'Execute batch_04_users_151_200.sql'
        WHEN last_complete < 250 THEN 'Execute batch_05_users_201_250.sql'
        WHEN last_complete < 300 THEN 'Execute batch_06_users_251_300.sql'
        WHEN last_complete < 350 THEN 'Execute batch_07_users_301_350.sql'
        WHEN last_complete < 400 THEN 'Execute batch_08_users_351_400.sql'
        WHEN last_complete < 450 THEN 'Execute batch_09_users_401_450.sql'
        WHEN last_complete < 500 THEN 'Execute batch_10_users_451_500.sql'
        WHEN last_complete < 550 THEN 'Execute batch_11_users_501_550.sql'
        WHEN last_complete < 600 THEN 'Execute batch_12_users_551_600.sql'
        WHEN last_complete < 650 THEN 'Execute batch_13_users_601_650.sql'
        WHEN last_complete < 700 THEN 'Execute batch_14_users_651_700.sql'
        WHEN last_complete < 750 THEN 'Execute batch_15_users_701_750.sql'
        WHEN last_complete < 800 THEN 'Execute batch_16_users_751_800.sql'
        WHEN last_complete < 850 THEN 'Execute batch_17_users_801_850.sql'
        WHEN last_complete < 900 THEN 'Execute batch_18_users_851_900.sql'
        WHEN last_complete < 950 THEN 'Execute batch_19_users_901_950.sql'
        WHEN last_complete < 1000 THEN 'Execute batch_20_users_951_1000.sql'
        ELSE 'Todos os posts criados! Execute populate_likes.sql'
    END as proximo_passo
FROM max_complete_user;
