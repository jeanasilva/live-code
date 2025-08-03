#!/usr/bin/env python3
"""
Script para testar diretamente as queries do banco sem servidor
"""

import time
from database import get_db, User, Post, Like
from sqlalchemy import func, desc, text

def test_database_performance():
    """Testa performance das queries diretamente no banco"""
    
    print("🔍 Testando Performance das Queries Diretamente no Banco")
    print("=" * 60)
    
    db = next(get_db())
    
    # Teste 1: Buscar usuários básicos
    print("\n📊 Teste 1: Buscar usuários básicos")
    start_time = time.time()
    users = db.query(User).limit(20).all()
    end_time = time.time()
    print(f"✅ {len(users)} usuários em {end_time - start_time:.3f}s")
    
    # Teste 2: Estatísticas de posts
    print("\n📊 Teste 2: Estatísticas de posts por usuário")
    start_time = time.time()
    user_ids = [user.id for user in users[:10]]
    posts_stats = db.query(
        Post.user_id,
        func.count(Post.id).label('total_posts')
    ).filter(Post.user_id.in_(user_ids)).group_by(Post.user_id).all()
    end_time = time.time()
    print(f"✅ Estatísticas de {len(posts_stats)} usuários em {end_time - start_time:.3f}s")
    
    # Teste 3: Posts com window function (otimizada)
    print("\n📊 Teste 3: Posts com window function")
    start_time = time.time()
    posts_with_row_num = db.execute(text(f"""
        SELECT p.*, 
               ROW_NUMBER() OVER (PARTITION BY p.user_id ORDER BY p.created_at DESC) as rn
        FROM posts p 
        WHERE p.user_id IN ({','.join(map(str, user_ids))})
        LIMIT 200
    """)).fetchall()
    end_time = time.time()
    print(f"✅ {len(posts_with_row_num)} posts com ranking em {end_time - start_time:.3f}s")
    
    # Teste 4: Contagem de likes em batch
    print("\n📊 Teste 4: Contagem de likes em batch")
    start_time = time.time()
    post_ids = [post.id for post in posts_with_row_num[:50]]
    if post_ids:
        likes_counts = db.query(
            Like.post_id,
            func.count(Like.id).label('likes_count')
        ).filter(Like.post_id.in_(post_ids)).group_by(Like.post_id).all()
        end_time = time.time()
        print(f"✅ Contagem de likes de {len(post_ids)} posts em {end_time - start_time:.3f}s")
        print(f"📈 {len(likes_counts)} posts com likes encontrados")
    else:
        print("⚠️  Nenhum post encontrado para testar likes")
    
    # Teste 5: Query completa simulada
    print("\n📊 Teste 5: Query completa simulada (como no endpoint)")
    start_time = time.time()
    
    # Simular o processo completo
    test_user_ids = [1, 2, 3, 4, 5]
    
    # 1. Estatísticas básicas
    posts_stats = db.query(
        Post.user_id,
        func.count(Post.id).label('total_posts')
    ).filter(Post.user_id.in_(test_user_ids)).group_by(Post.user_id).all()
    
    # 2. Posts com window function
    posts_query = db.execute(text(f"""
        SELECT p.*, 
               ROW_NUMBER() OVER (PARTITION BY p.user_id ORDER BY p.created_at DESC) as rn
        FROM posts p 
        WHERE p.user_id IN ({','.join(map(str, test_user_ids))})
    """)).fetchall()
    
    # 3. Filtrar posts (top 10 por usuário)
    filtered_posts = [p for p in posts_query if p.rn <= 10]
    post_ids_for_likes = [p.id for p in filtered_posts]
    
    # 4. Contagem de likes
    if post_ids_for_likes:
        likes_counts = db.query(
            Like.post_id,
            func.count(Like.id).label('likes_count')
        ).filter(Like.post_id.in_(post_ids_for_likes)).group_by(Like.post_id).all()
    
    end_time = time.time()
    print(f"✅ Query completa para {len(test_user_ids)} usuários em {end_time - start_time:.3f}s")
    print(f"📝 {len(filtered_posts)} posts processados")
    if post_ids_for_likes:
        print(f"❤️  {len(likes_counts)} contagens de likes")
    
    # Teste 6: Verificar tamanhos das tabelas
    print("\n📊 Teste 6: Tamanhos das tabelas")
    users_count = db.query(User).count()
    posts_count = db.query(Post).count()
    likes_count = db.query(Like).count()
    
    print(f"👥 Usuários: {users_count:,}")
    print(f"📝 Posts: {posts_count:,}")
    print(f"❤️  Likes: {likes_count:,}")
    
    # Calcular médias
    if users_count > 0:
        avg_posts = posts_count / users_count
        print(f"📊 Média de posts por usuário: {avg_posts:.1f}")
    
    if posts_count > 0:
        avg_likes = likes_count / posts_count
        print(f"📊 Média de likes por post: {avg_likes:.1f}")
    
    db.close()
    
    print(f"\n{'='*60}")
    print("🏁 Teste de Performance do Banco Concluído!")
    
def test_specific_user_performance():
    """Testa performance para usuários específicos"""
    
    print("\n🎯 Testando Performance para Usuários Específicos")
    print("=" * 50)
    
    db = next(get_db())
    
    # Buscar usuários com mais posts
    print("\n📊 Buscando usuários com mais posts...")
    top_users = db.query(
        User.id,
        User.username,
        func.count(Post.id).label('posts_count')
    ).join(Post)\
     .group_by(User.id, User.username)\
     .order_by(desc(func.count(Post.id)))\
     .limit(5)\
     .all()
    
    for user in top_users:
        print(f"👤 {user.username}: {user.posts_count:,} posts")
        
        # Testar performance para este usuário específico
        start_time = time.time()
        
        # Buscar posts do usuário com likes
        user_posts = db.execute(text(f"""
            SELECT p.*, 
                   ROW_NUMBER() OVER (ORDER BY p.created_at DESC) as rn
            FROM posts p 
            WHERE p.user_id = {user.id}
            LIMIT 20
        """)).fetchall()
        
        # Buscar likes dos posts
        if user_posts:
            post_ids = [p.id for p in user_posts]
            likes_counts = db.query(
                Like.post_id,
                func.count(Like.id).label('likes_count')
            ).filter(Like.post_id.in_(post_ids)).group_by(Like.post_id).all()
            
            end_time = time.time()
            print(f"   ⏱️  {len(user_posts)} posts + likes em {end_time - start_time:.3f}s")
            print(f"   ❤️  {len(likes_counts)} posts com likes")
        
    db.close()

if __name__ == "__main__":
    try:
        test_database_performance()
        test_specific_user_performance()
        
        print("\n💡 Resumo das Otimizações Implementadas:")
        print("   🔹 Queries em batch para múltiplos usuários")
        print("   🔹 Window functions para limitar resultados")
        print("   🔹 Contagem de likes em batch")
        print("   🔹 Eliminação de N+1 queries")
        print("   🔹 Uso de dicionários para acesso rápido")
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()
