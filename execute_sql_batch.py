#!/usr/bin/env python3
"""
Script para executar inserções em massa no banco SQLite de forma eficiente
"""

import sqlite3
import time
from datetime import datetime
import os

def execute_sql_file(db_path, sql_file):
    """Executa um arquivo SQL no banco"""
    try:
        with open(sql_file, 'r', encoding='utf-8') as f:
            sql_content = f.read()
        
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print(f"Executando {sql_file}...")
        start_time = time.time()
        
        cursor.executescript(sql_content)
        conn.commit()
        
        end_time = time.time()
        print(f"✅ {sql_file} executado em {end_time - start_time:.2f} segundos")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Erro ao executar {sql_file}: {e}")
        return False

def check_database_status(db_path):
    """Verifica o status atual do banco"""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM users")
        users_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM posts")
        posts_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM likes")
        likes_count = cursor.fetchone()[0]
        
        conn.close()
        
        print(f"""
📊 Status atual do banco:
   👥 Usuários: {users_count:,}
   📝 Posts: {posts_count:,}
   ❤️  Likes: {likes_count:,}
        """)
        
        return users_count, posts_count, likes_count
        
    except Exception as e:
        print(f"❌ Erro ao verificar status: {e}")
        return 0, 0, 0

def execute_batch_inserts(db_path):
    """Executa inserções em lotes para 1M de posts"""
    print("🚀 Iniciando inserção em massa de dados...")
    
    # Verificar status inicial
    users_count, posts_count, likes_count = check_database_status(db_path)
    
    if users_count < 1000:
        print("📝 Criando 1000 usuários...")
        create_users_sql = """
        -- Criar usuários se não existirem
        INSERT OR IGNORE INTO users (username, email, created_at, updated_at)
        WITH RECURSIVE number_series(x) AS (
            SELECT 1
            UNION ALL
            SELECT x + 1 FROM number_series WHERE x < 1000
        )
        SELECT 
            'user_' || PRINTF('%04d', x) as username,
            'user' || x || '@example.com' as email,
            datetime('now', '-' || (ABS(RANDOM()) % 365) || ' days', '-' || (ABS(RANDOM()) % 24) || ' hours') as created_at,
            datetime('now', '-' || (ABS(RANDOM()) % 30) || ' days', '-' || (ABS(RANDOM()) % 24) || ' hours') as updated_at
        FROM number_series;
        """
        
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.executescript(create_users_sql)
        conn.commit()
        conn.close()
        print("✅ Usuários criados!")
    
    # Executar inserção de posts em batches
    print("📝 Iniciando inserção de posts em batches...")
    
    batch_size = 50000  # 50k posts por batch
    total_batches = 20  # 20 batches = 1M posts
    
    for batch in range(1, total_batches + 1):
        start_user = ((batch - 1) * 50) + 1
        end_user = batch * 50
        
        print(f"📦 Executando Batch {batch}/{total_batches} (usuários {start_user}-{end_user})...")
        
        batch_sql = f"""
        -- Batch {batch}: Posts para usuários {start_user} a {end_user}
        INSERT INTO posts (title, content, user_id, created_at, updated_at)
        WITH RECURSIVE 
        user_range(user_id) AS (
            SELECT {start_user}
            UNION ALL
            SELECT user_id + 1 FROM user_range WHERE user_id < {end_user}
        ),
        post_numbers(post_num) AS (
            SELECT 1
            UNION ALL
            SELECT post_num + 1 FROM post_numbers WHERE post_num < 1000
        )
        SELECT 
            'Post #' || ((u.user_id - 1) * 1000 + p.post_num) || ' by user_' || PRINTF('%04d', u.user_id) as title,
            'Content of post ' || ((u.user_id - 1) * 1000 + p.post_num) || 
            '. Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. ' ||
            'Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris. Post criado pelo usuário ' || u.user_id || '.' as content,
            u.user_id as user_id,
            datetime('now', '-' || (ABS(RANDOM()) % 365) || ' days', '-' || (ABS(RANDOM()) % 24) || ' hours') as created_at,
            datetime('now', '-' || (ABS(RANDOM()) % 30) || ' days', '-' || (ABS(RANDOM()) % 24) || ' hours') as updated_at
        FROM user_range u
        CROSS JOIN post_numbers p;
        """
        
        try:
            start_time = time.time()
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.executescript(batch_sql)
            conn.commit()
            conn.close()
            
            end_time = time.time()
            
            # Verificar progresso
            users_count, posts_count, likes_count = check_database_status(db_path)
            
            print(f"✅ Batch {batch} completo em {end_time - start_time:.2f}s - Total posts: {posts_count:,}")
            
        except Exception as e:
            print(f"❌ Erro no batch {batch}: {e}")
            break
    
    print("🎉 Inserção de posts concluída!")
    
    # Verificar status final
    users_count, posts_count, likes_count = check_database_status(db_path)
    
    if posts_count >= 900000:  # Se temos pelo menos 900k posts, criar likes
        print("❤️ Criando likes para os posts...")
        create_likes_sql = """
        -- Criar likes aleatórios
        INSERT INTO likes (user_id, post_id, created_at)
        SELECT 
            (ABS(RANDOM()) % 1000) + 1 as user_id,
            p.id as post_id,
            datetime('now', '-' || (ABS(RANDOM()) % 180) || ' days', '-' || (ABS(RANDOM()) % 24) || ' hours') as created_at
        FROM posts p
        WHERE (ABS(RANDOM()) % 100) < 15  -- 15% dos posts recebem likes
        ORDER BY RANDOM()
        LIMIT 150000;  -- Máximo 150k likes
        """
        
        try:
            start_time = time.time()
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.executescript(create_likes_sql)
            conn.commit()
            conn.close()
            end_time = time.time()
            
            print(f"✅ Likes criados em {end_time - start_time:.2f}s")
            
        except Exception as e:
            print(f"❌ Erro ao criar likes: {e}")
    
    # Status final
    print("\n🏁 PROCESSO CONCLUÍDO!")
    check_database_status(db_path)

if __name__ == "__main__":
    db_path = "database.db"
    
    if not os.path.exists(db_path):
        print(f"❌ Banco de dados {db_path} não encontrado!")
        exit(1)
    
    print(f"🎯 Executando inserção em massa no banco: {db_path}")
    print(f"⏰ Início: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    execute_batch_inserts(db_path)
    
    print(f"⏰ Fim: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
