import pytest
from faker import Faker
from conftest import client, db

fake = Faker('pt_BR')

class TestIntegration:
    """Testes de integração que cobrem cenários mais complexos"""
    
    def test_complete_blog_workflow(self, client):
        """Testa um fluxo completo de blog: criar usuários, posts e likes"""
        
        # 1. Criar múltiplos usuários
        users = []
        for _ in range(3):
            user_data = {
                "username": fake.user_name(),
                "email": fake.email()
            }
            response = client.post("/users/", json=user_data)
            assert response.status_code == 200
            users.append(response.json())
        
        # 2. Cada usuário cria posts
        posts = []
        for user in users:
            for _ in range(2):  # 2 posts por usuário
                post_data = {
                    "title": fake.sentence(nb_words=4),
                    "content": fake.text(max_nb_chars=500)
                }
                response = client.post(f"/posts/?user_id={user['id']}", json=post_data)
                assert response.status_code == 200
                posts.append(response.json())
        
        # 3. Verificar que temos 6 posts no total
        response = client.get("/posts/")
        assert response.status_code == 200
        assert len(response.json()) == 6
        
        # 4. Usuários curtindo posts de outros usuários
        for i, user in enumerate(users):
            for j, post in enumerate(posts):
                # Cada usuário curte posts que não são seus
                if post["user_id"] != user["id"]:
                    like_data = {"post_id": post["id"]}
                    response = client.post(f"/likes/?user_id={user['id']}", json=like_data)
                    assert response.status_code == 200
        
        # 5. Verificar contagem de likes nos posts
        for post in posts:
            response = client.get(f"/posts/{post['id']}")
            assert response.status_code == 200
            post_data = response.json()
            # Cada post deve ter likes de 2 usuários (todos exceto o autor)
            assert post_data["likes_count"] == 2
        
        # 6. Verificar dados de um usuário com seus posts
        user_response = client.get(f"/users/{users[0]['id']}")
        assert user_response.status_code == 200
        user_data = user_response.json()
        assert len(user_data["posts"]) == 2
        for post in user_data["posts"]:
            assert post["likes_count"] == 2
    
    def test_user_deletion_cascade(self, client):
        """Testa se a deleção de usuário remove posts e likes em cascata"""
        
        # 1. Criar dois usuários
        user1_data = {
            "username": fake.user_name(),
            "email": fake.email()
        }
        user2_data = {
            "username": fake.user_name(),
            "email": fake.email()
        }
        
        user1_response = client.post("/users/", json=user1_data)
        user2_response = client.post("/users/", json=user2_data)
        user1 = user1_response.json()
        user2 = user2_response.json()
        
        # 2. User1 cria posts
        posts = []
        for _ in range(2):
            post_data = {
                "title": fake.sentence(nb_words=4),
                "content": fake.text(max_nb_chars=500)
            }
            response = client.post(f"/posts/?user_id={user1['id']}", json=post_data)
            posts.append(response.json())
        
        # 3. User2 curte os posts do User1
        for post in posts:
            like_data = {"post_id": post["id"]}
            client.post(f"/likes/?user_id={user2['id']}", json=like_data)
        
        # 4. User1 curte um post (para testar remoção de likes)
        like_data = {"post_id": posts[0]["id"]}
        client.post(f"/likes/?user_id={user1['id']}", json=like_data)
        
        # 5. Verificar estado inicial
        response = client.get("/posts/")
        assert len(response.json()) == 2
        
        response = client.get(f"/posts/{posts[0]['id']}/likes")
        assert len(response.json()) == 2  # User1 e User2 curtiram
        
        # 6. Deletar User1
        response = client.delete(f"/users/{user1['id']}")
        assert response.status_code == 200
        
        # 7. Verificar que posts do User1 foram deletados
        response = client.get("/posts/")
        assert len(response.json()) == 0
        
        # 8. Verificar que User1 não existe mais
        response = client.get(f"/users/{user1['id']}")
        assert response.status_code == 404
        
        # 9. Verificar que User2 ainda existe
        response = client.get(f"/users/{user2['id']}")
        assert response.status_code == 200
    
    def test_post_deletion_removes_likes(self, client):
        """Testa se a deleção de post remove os likes associados"""
        
        # 1. Criar usuários
        users = []
        for _ in range(3):
            user_data = {
                "username": fake.user_name(),
                "email": fake.email()
            }
            response = client.post("/users/", json=user_data)
            users.append(response.json())
        
        # 2. Criar post
        post_data = {
            "title": fake.sentence(nb_words=4),
            "content": fake.text(max_nb_chars=500)
        }
        response = client.post(f"/posts/?user_id={users[0]['id']}", json=post_data)
        post = response.json()
        
        # 3. Todos os usuários curtem o post
        for user in users:
            like_data = {"post_id": post["id"]}
            client.post(f"/likes/?user_id={user['id']}", json=like_data)
        
        # 4. Verificar likes
        response = client.get(f"/posts/{post['id']}/likes")
        assert len(response.json()) == 3
        
        # 5. Deletar post
        response = client.delete(f"/posts/{post['id']}?user_id={users[0]['id']}")
        assert response.status_code == 200
        
        # 6. Verificar que post não existe mais
        response = client.get(f"/posts/{post['id']}")
        assert response.status_code == 404
        
        # 7. Tentar acessar likes do post deletado
        response = client.get(f"/posts/{post['id']}/likes")
        assert response.status_code == 404
    
    def test_bulk_operations_performance(self, client):
        """Testa operações em lote para verificar performance básica"""
        
        # 1. Criar 10 usuários
        users = []
        for i in range(10):
            user_data = {
                "username": f"{fake.user_name()}_{i}",
                "email": f"{i}_{fake.email()}"
            }
            response = client.post("/users/", json=user_data)
            assert response.status_code == 200
            users.append(response.json())
        
        # 2. Cada usuário cria 5 posts
        posts = []
        for user in users:
            for j in range(5):
                post_data = {
                    "title": f"{fake.sentence(nb_words=4)} - {j}",
                    "content": fake.text(max_nb_chars=500)
                }
                response = client.post(f"/posts/?user_id={user['id']}", json=post_data)
                assert response.status_code == 200
                posts.append(response.json())
        
        # 3. Verificar que temos 50 posts
        response = client.get("/posts/")
        assert response.status_code == 200
        assert len(response.json()) == 50
        
        # 4. Teste de paginação
        response = client.get("/posts/?skip=0&limit=10")
        assert response.status_code == 200
        assert len(response.json()) == 10
        
        response = client.get("/posts/?skip=40&limit=20")
        assert response.status_code == 200
        assert len(response.json()) == 10  # Só restam 10 posts após skip=40
        
        # 5. Cada usuário curte 10 posts aleatórios (não seus)
        import random
        for user in users:
            user_posts = [p for p in posts if p["user_id"] == user["id"]]
            other_posts = [p for p in posts if p["user_id"] != user["id"]]
            
            # Selecionar 10 posts aleatórios para curtir
            posts_to_like = random.sample(other_posts, min(10, len(other_posts)))
            
            for post in posts_to_like:
                like_data = {"post_id": post["id"]}
                response = client.post(f"/likes/?user_id={user['id']}", json=like_data)
                assert response.status_code == 200
    
    def test_data_consistency(self, client):
        """Testa consistência dos dados entre diferentes endpoints"""
        
        # 1. Criar usuário
        user_data = {
            "username": fake.user_name(),
            "email": fake.email()
        }
        user_response = client.post("/users/", json=user_data)
        user = user_response.json()
        
        # 2. Criar posts
        posts = []
        for i in range(3):
            post_data = {
                "title": f"Post {i+1}: {fake.sentence(nb_words=4)}",
                "content": fake.text(max_nb_chars=500)
            }
            response = client.post(f"/posts/?user_id={user['id']}", json=post_data)
            posts.append(response.json())
        
        # 3. Verificar consistência entre GET /users/{id} e GET /posts/
        user_detail = client.get(f"/users/{user['id']}").json()
        all_posts = client.get("/posts/").json()
        
        # Posts do usuário devem ser consistentes
        user_post_ids = [p["id"] for p in user_detail["posts"]]
        all_post_ids = [p["id"] for p in all_posts if p["user_id"] == user["id"]]
        
        assert set(user_post_ids) == set(all_post_ids)
        assert len(user_post_ids) == 3
        
        # 4. Adicionar likes e verificar consistência
        like_data = {"post_id": posts[0]["id"]}
        client.post(f"/likes/?user_id={user['id']}", json=like_data)
        
        # Verificar consistência da contagem de likes
        post_detail = client.get(f"/posts/{posts[0]['id']}").json()
        post_likes = client.get(f"/posts/{posts[0]['id']}/likes").json()
        
        assert post_detail["likes_count"] == len(post_likes)
        assert post_detail["likes_count"] == len(post_detail["likes"])
        assert post_detail["likes_count"] == 1
    
    def test_error_handling_edge_cases(self, client):
        """Testa casos extremos e tratamento de erros"""
        
        # 1. Criar usuário com dados no limite
        user_data = {
            "username": "a" * 50,  # Username longo
            "email": fake.email()
        }
        response = client.post("/users/", json=user_data)
        assert response.status_code == 200
        user = response.json()
        
        # 2. Criar post com conteúdo longo
        post_data = {
            "title": "A" * 100,  # Título longo
            "content": "B" * 2000  # Conteúdo muito longo
        }
        response = client.post(f"/posts/?user_id={user['id']}", json=post_data)
        assert response.status_code == 200
        post = response.json()
        
        # 3. Tentar operações com IDs negativos
        response = client.get("/users/-1")
        assert response.status_code == 404
        
        response = client.get("/posts/-1")
        assert response.status_code == 404
        
        # 4. Tentar like com IDs inválidos
        like_data = {"post_id": -1}
        response = client.post(f"/likes/?user_id={user['id']}", json=like_data)
        assert response.status_code == 404
        
        # 5. Tentar operações sem parâmetros obrigatórios
        response = client.post("/posts/", json=post_data)  # Sem user_id
        assert response.status_code == 422  # Validation error
