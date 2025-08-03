"""
Script para popular o banco de dados com dados de teste usando Faker
"""
import os
import sys
from faker import Faker
from sqlalchemy.orm import Session
from database import SessionLocal, User, Post, Like, Base, engine
import random
from datetime import datetime, timedelta

fake = Faker('pt_BR')

def drop_all_data():
    """Remove todos os dados do banco"""
    print("🗑️ Removendo todos os dados existentes...")
    
    db = SessionLocal()
    try:
        # Deletar em ordem para respeitar foreign keys
        db.query(Like).delete()
        db.query(Post).delete()
        db.query(User).delete()
        db.commit()
        print("✅ Todos os dados foram removidos")
    except Exception as e:
        print(f"❌ Erro ao remover dados: {e}")
        db.rollback()
    finally:
        db.close()

def recreate_tables():
    """Recria todas as tabelas"""
    print("🔄 Recriando estrutura das tabelas...")
    
    try:
        # Drop e recria todas as tabelas
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)
        print("✅ Tabelas recriadas com sucesso")
    except Exception as e:
        print(f"❌ Erro ao recriar tabelas: {e}")

def create_1000_users_with_posts_and_likes():
    """Cria 1000 usuários com 1000 posts cada e likes relacionados"""
    db = SessionLocal()
    
    try:
        print("🚀 Iniciando criação de 1000 usuários com 1000 posts cada...")
        
        # 1. Criar 1000 usuários
        print("👥 Criando 1000 usuários...")
        user_ids = []
        for i in range(1000):
            user = User(
                username=f"user_{i:04d}_{fake.user_name()}",
                email=f"user{i:04d}@{fake.domain_name()}"
            )
            db.add(user)
            
            if (i + 1) % 100 == 0:
                db.commit()  # Commit a cada 100 usuários
                # Buscar IDs dos usuários criados
                recent_users = db.query(User.id).offset(i - 99).limit(100).all()
                user_ids.extend([u.id for u in recent_users])
                print(f"   ✅ {i + 1} usuários criados")
        
        db.commit()
        
        # Buscar todos os IDs dos usuários
        if len(user_ids) < 1000:
            all_user_ids = db.query(User.id).all()
            user_ids = [u.id for u in all_user_ids]
        
        print("✅ 1000 usuários criados com sucesso!")
        
        # 2. Cada usuário cria EXATAMENTE 1000 posts
        print("📝 Criando 1000 posts para cada usuário (1.000.000 posts total)...")
        post_ids = []
        post_user_mapping = {}  # Mapear post_id -> user_id
        
        total_posts_created = 0
        for user_idx, user_id in enumerate(user_ids):
            # Cada usuário cria EXATAMENTE 1000 posts
            for post_idx in range(1000):
                # Criar datas aleatórias nos últimos 2 anos
                created_date = fake.date_time_between(start_date='-2y', end_date='now')
                
                post = Post(
                    title=fake.sentence(nb_words=random.randint(3, 10)),
                    content=fake.text(max_nb_chars=random.randint(200, 2000)),
                    user_id=user_id,
                    created_at=created_date,
                    updated_at=created_date
                )
                db.add(post)
                total_posts_created += 1
            
            # Commit a cada 10 usuários (10.000 posts por vez)
            if (user_idx + 1) % 10 == 0:
                db.commit()
                print(f"   ✅ {total_posts_created} posts criados ({user_idx + 1}/1000 usuários)")
        
        db.commit()
        print(f"✅ {total_posts_created} posts criados com sucesso!")
        
        # 3. Buscar todos os posts criados para criar likes
        print("📋 Buscando informações dos posts para criar likes...")
        all_posts_info = db.query(Post.id, Post.user_id).all()
        post_user_mapping = {post_id: user_id for post_id, user_id in all_posts_info}
        post_ids = list(post_user_mapping.keys())
        
        print(f"✅ {len(post_ids)} posts encontrados")
        
        # 4. Criar likes: cada post recebe entre 0 e 100 likes
        print("❤️ Criando likes para os posts...")
        
        total_likes = 0
        batch_size = 10000  # Processar 10k posts por vez
        
        for batch_start in range(0, len(post_ids), batch_size):
            batch_end = min(batch_start + batch_size, len(post_ids))
            batch_post_ids = post_ids[batch_start:batch_end]
            
            for post_id in batch_post_ids:
                # Número aleatório de likes entre 0 e 100
                num_likes = random.randint(0, 100)
                
                if num_likes > 0:
                    # Obter autor do post
                    post_author_id = post_user_mapping[post_id]
                    
                    # Selecionar usuários aleatórios para curtir (exceto o autor)
                    available_user_ids = [uid for uid in user_ids if uid != post_author_id]
                    
                    # Garantir que não curtamos mais usuários do que disponível
                    num_likes = min(num_likes, len(available_user_ids))
                    
                    if num_likes > 0:
                        selected_user_ids = random.sample(available_user_ids, num_likes)
                        
                        for user_id in selected_user_ids:
                            # Data do like
                            like_date = fake.date_time_between(start_date='-1y', end_date='now')
                            
                            like = Like(
                                user_id=user_id,
                                post_id=post_id,
                                created_at=like_date
                            )
                            db.add(like)
                            total_likes += 1
            
            # Commit do batch
            db.commit()
            print(f"   ✅ Likes criados para {batch_end} posts ({total_likes} likes total)")
        
        print(f"✅ {total_likes} likes criados com sucesso!")
        
        # 5. Estatísticas finais
        final_users = db.query(User).count()
        final_posts = db.query(Post).count()
        final_likes = db.query(Like).count()
        
        print(f"\n🎉 Banco de dados populado com sucesso!")
        print(f"📊 Estatísticas finais:")
        print(f"   👥 Usuários: {final_users}")
        print(f"   📝 Posts: {final_posts}")
        print(f"   ❤️ Likes: {final_likes}")
        
        # Estatísticas extras
        avg_posts_per_user = final_posts / final_users if final_users > 0 else 0
        avg_likes_per_post = final_likes / final_posts if final_posts > 0 else 0
        
        print(f"   📈 Média de posts por usuário: {avg_posts_per_user:.1f}")
        print(f"   📈 Média de likes por post: {avg_likes_per_post:.1f}")
        
        # Verificação
        if final_users == 1000 and final_posts == 1000000:
            print("✅ Dados criados conforme especificado: 1000 usuários, 1.000.000 posts")
        else:
            print(f"⚠️ Atenção: Esperado 1000 usuários e 1.000.000 posts")
        
    except Exception as e:
        print(f"❌ Erro ao criar dados: {e}")
        db.rollback()
        raise
    finally:
        db.close()

def create_sample_data():
    """Cria uma amostra menor de dados para testes rápidos"""
    db = SessionLocal()
    
    try:
        print("🚀 Criando dados de amostra (50 usuários, posts e likes variados)...")
        
        # Criar 50 usuários
        users = []
        for i in range(50):
            user = User(
                username=f"sample_user_{i:02d}_{fake.user_name()}",
                email=f"sample{i:02d}@{fake.domain_name()}"
            )
            db.add(user)
            users.append(user)
        
        db.commit()
        
        for user in users:
            db.refresh(user)
        
        print("✅ 50 usuários criados")
        
        # Cada usuário cria entre 3 e 8 posts
        posts = []
        for user in users:
            num_posts = random.randint(3, 8)
            for j in range(num_posts):
                post = Post(
                    title=fake.sentence(nb_words=random.randint(3, 8)),
                    content=fake.text(max_nb_chars=random.randint(100, 800)),
                    user_id=user.id
                )
                db.add(post)
                posts.append(post)
        
        db.commit()
        
        for post in posts:
            db.refresh(post)
        
        print(f"✅ {len(posts)} posts criados")
        
        # Criar likes variados
        total_likes = 0
        for post in posts:
            num_likes = random.randint(0, 15)
            if num_likes > 0:
                available_users = [u for u in users if u.id != post.user_id]
                num_likes = min(num_likes, len(available_users))
                
                if num_likes > 0:
                    selected_users = random.sample(available_users, num_likes)
                    
                    for user in selected_users:
                        like = Like(
                            user_id=user.id,
                            post_id=post.id
                        )
                        db.add(like)
                        total_likes += 1
        
        db.commit()
        print(f"✅ {total_likes} likes criados")
        print("🎉 Dados de amostra criados com sucesso!")
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--sample":
        # Limpar dados existentes
        drop_all_data()
        recreate_tables()
        create_sample_data()
    else:
        # Limpar dados existentes
        drop_all_data()
        recreate_tables()
        create_1000_users_with_posts_and_likes()
