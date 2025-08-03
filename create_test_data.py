"""
Script para testar os novos endpoints com dados menores
"""
import os
import sys
from faker import Faker
from sqlalchemy.orm import Session
from database import SessionLocal, User, Post, Like, Base, engine
import random

fake = Faker('pt_BR')

def create_test_data_small():
    """Cria dados pequenos para teste: 10 usuários, 100 posts cada"""
    
    # Limpar dados existentes
    print("🗑️ Removendo dados existentes...")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        print("🚀 Criando dados de teste (10 usuários, 100 posts cada)...")
        
        # 1. Criar 10 usuários
        users = []
        for i in range(10):
            user = User(
                username=f"testuser_{i:02d}_{fake.user_name()}",
                email=f"test{i:02d}@{fake.domain_name()}"
            )
            db.add(user)
            users.append(user)
        
        db.commit()
        
        for user in users:
            db.refresh(user)
        
        print("✅ 10 usuários criados")
        
        # 2. Cada usuário cria 100 posts
        all_posts = []
        for user in users:
            for j in range(100):
                post = Post(
                    title=fake.sentence(nb_words=random.randint(3, 8)),
                    content=fake.text(max_nb_chars=random.randint(200, 1000)),
                    user_id=user.id,
                    created_at=fake.date_time_between(start_date='-1y', end_date='now')
                )
                db.add(post)
                all_posts.append(post)
        
        db.commit()
        
        for post in all_posts:
            db.refresh(post)
        
        print("✅ 1.000 posts criados")
        
        # 3. Criar likes variados
        total_likes = 0
        for post in all_posts:
            num_likes = random.randint(0, 8)  # 0 a 8 likes por post
            if num_likes > 0:
                available_users = [u for u in users if u.id != post.user_id]
                num_likes = min(num_likes, len(available_users))
                
                if num_likes > 0:
                    selected_users = random.sample(available_users, num_likes)
                    
                    for user in selected_users:
                        like = Like(
                            user_id=user.id,
                            post_id=post.id,
                            created_at=fake.date_time_between(
                                start_date=post.created_at,
                                end_date='now'
                            )
                        )
                        db.add(like)
                        total_likes += 1
        
        db.commit()
        
        print(f"✅ {total_likes} likes criados")
        
        # Estatísticas finais
        final_users = db.query(User).count()
        final_posts = db.query(Post).count()
        final_likes = db.query(Like).count()
        
        print(f"\n🎉 Dados de teste criados!")
        print(f"📊 Estatísticas:")
        print(f"   👥 Usuários: {final_users}")
        print(f"   📝 Posts: {final_posts}")
        print(f"   ❤️ Likes: {final_likes}")
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_test_data_small()
