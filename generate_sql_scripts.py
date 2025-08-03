#!/usr/bin/env python3
"""
Gerador de scripts SQL para popular o banco de dados
Cria arquivos SQL otimizados que podem ser executados no DBeaver
"""

def generate_batch_sql(batch_num, start_user, end_user, output_file):
    """Gera um arquivo SQL para um batch específico"""
    
    sql_content = f"""-- BATCH {batch_num}: Usuários {start_user}-{end_user} ({(end_user - start_user + 1) * 1000:,} posts)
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

-- Inserir posts para usuários {start_user} a {end_user}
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
    (SELECT x FROM temp_numbers WHERE x BETWEEN {start_user} AND {end_user}) u
CROSS JOIN 
    temp_numbers p;

COMMIT;

-- Verificar progresso
SELECT 'Batch {batch_num} completo. Total de posts na tabela: ' || COUNT(*) FROM posts;
SELECT 'Posts inseridos neste batch: ' || COUNT(*) FROM posts WHERE user_id BETWEEN {start_user} AND {end_user};
"""
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(sql_content)
    
    print(f"Arquivo {output_file} criado com sucesso!")

def generate_likes_sql():
    """Gera script SQL para criar likes"""
    
    sql_content = """-- Script para inserir LIKES nos posts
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
"""
    
    with open('populate_likes.sql', 'w', encoding='utf-8') as f:
        f.write(sql_content)
    
    print("Arquivo populate_likes.sql criado!")

def main():
    """Gera todos os arquivos SQL necessários"""
    
    print("Gerando scripts SQL para popular banco de dados...")
    print("=" * 50)
    
    # Gerar batches de 50 usuários cada (20 batches total)
    batch_size = 50
    total_users = 1000
    
    for i in range(0, total_users, batch_size):
        batch_num = (i // batch_size) + 1
        start_user = i + 1
        end_user = min(i + batch_size, total_users)
        filename = f"batch_{batch_num:02d}_users_{start_user:03d}_{end_user:03d}.sql"
        
        generate_batch_sql(batch_num, start_user, end_user, filename)
    
    # Gerar script para likes
    generate_likes_sql()
    
    print("=" * 50)
    print("Scripts gerados com sucesso!")
    print(f"Total de arquivos: {total_users // batch_size} batches + 1 arquivo de likes")
    print("\\nInstruções:")
    print("1. Execute os arquivos batch_XX em ordem no DBeaver")
    print("2. Execute populate_likes.sql por último")
    print("3. Monitore o progresso através das queries SELECT no final de cada arquivo")

if __name__ == "__main__":
    main()
