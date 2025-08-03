import pytest
from faker import Faker
from conftest import client, db

fake = Faker('pt_BR')

class TestLikeRoutes:
    
    def setup_user_and_post(self, client):
        """Helper para criar um usuário e um post para os testes"""
        # Criar usuário
        user_data = {
            "username": fake.user_name(),
            "email": fake.email()
        }
        user_response = client.post("/users/", json=user_data)
        user = user_response.json()
        
        # Criar post
        post_data = {
            "title": fake.sentence(nb_words=4),
            "content": fake.text(max_nb_chars=500)
        }
        post_response = client.post(f"/posts/?user_id={user['id']}", json=post_data)
        post = post_response.json()
        
        return user, post
    
    def setup_user(self, client):
        """Helper para criar apenas um usuário"""
        user_data = {
            "username": fake.user_name(),
            "email": fake.email()
        }
        response = client.post("/users/", json=user_data)
        return response.json()
    
    def test_create_like_success(self, client):
        """Testa criação de like com sucesso"""
        user, post = self.setup_user_and_post(client)
        
        like_data = {
            "post_id": post["id"]
        }
        
        response = client.post(f"/likes/?user_id={user['id']}", json=like_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["user_id"] == user["id"]
        assert data["post_id"] == post["id"]
        assert "id" in data
        assert "created_at" in data
        assert "user" in data
        assert data["user"]["username"] == user["username"]
    
    def test_create_like_user_not_found(self, client):
        """Testa criação de like com usuário inexistente"""
        _, post = self.setup_user_and_post(client)
        
        like_data = {
            "post_id": post["id"]
        }
        
        response = client.post("/likes/?user_id=999", json=like_data)
        assert response.status_code == 404
        assert "Usuário não encontrado" in response.json()["detail"]
    
    def test_create_like_post_not_found(self, client):
        """Testa criação de like com post inexistente"""
        user = self.setup_user(client)
        
        like_data = {
            "post_id": 999
        }
        
        response = client.post(f"/likes/?user_id={user['id']}", json=like_data)
        assert response.status_code == 404
        assert "Post não encontrado" in response.json()["detail"]
    
    def test_create_like_duplicate(self, client):
        """Testa criação de like duplicado"""
        user, post = self.setup_user_and_post(client)
        
        like_data = {
            "post_id": post["id"]
        }
        
        # Criar primeiro like
        response1 = client.post(f"/likes/?user_id={user['id']}", json=like_data)
        assert response1.status_code == 200
        
        # Tentar criar segundo like
        response2 = client.post(f"/likes/?user_id={user['id']}", json=like_data)
        assert response2.status_code == 400
        assert "Usuário já curtiu este post" in response2.json()["detail"]
    
    def test_delete_like_by_id_success(self, client):
        """Testa deleção de like por ID com sucesso"""
        user, post = self.setup_user_and_post(client)
        
        # Criar like
        like_data = {
            "post_id": post["id"]
        }
        create_response = client.post(f"/likes/?user_id={user['id']}", json=like_data)
        created_like = create_response.json()
        
        # Deletar like
        response = client.delete(f"/likes/{created_like['id']}?user_id={user['id']}")
        assert response.status_code == 200
        assert "Like removido com sucesso" in response.json()["message"]
    
    def test_delete_like_by_id_not_found(self, client):
        """Testa deleção de like inexistente"""
        user = self.setup_user(client)
        
        response = client.delete(f"/likes/999?user_id={user['id']}")
        assert response.status_code == 404
        assert "Like não encontrado" in response.json()["detail"]
    
    def test_delete_like_by_id_unauthorized(self, client):
        """Testa deleção de like por usuário não autorizado"""
        user1, post = self.setup_user_and_post(client)
        user2 = self.setup_user(client)
        
        # Criar like com user1
        like_data = {
            "post_id": post["id"]
        }
        create_response = client.post(f"/likes/?user_id={user1['id']}", json=like_data)
        created_like = create_response.json()
        
        # Tentar deletar like com user2
        response = client.delete(f"/likes/{created_like['id']}?user_id={user2['id']}")
        assert response.status_code == 403
        assert "Não autorizado a remover este like" in response.json()["detail"]
    
    def test_unlike_post_success(self, client):
        """Testa remoção de like de um post específico com sucesso"""
        user, post = self.setup_user_and_post(client)
        
        # Criar like
        like_data = {
            "post_id": post["id"]
        }
        client.post(f"/likes/?user_id={user['id']}", json=like_data)
        
        # Remover like do post
        response = client.delete(f"/posts/{post['id']}/likes?user_id={user['id']}")
        assert response.status_code == 200
        assert "Like removido com sucesso" in response.json()["message"]
    
    def test_unlike_post_not_found(self, client):
        """Testa remoção de like inexistente de um post"""
        user, post = self.setup_user_and_post(client)
        
        # Tentar remover like que não existe
        response = client.delete(f"/posts/{post['id']}/likes?user_id={user['id']}")
        assert response.status_code == 404
        assert "Like não encontrado" in response.json()["detail"]
    
    def test_get_post_likes_empty(self, client):
        """Testa listagem de likes de um post quando não há likes"""
        user, post = self.setup_user_and_post(client)
        
        response = client.get(f"/posts/{post['id']}/likes")
        assert response.status_code == 200
        assert response.json() == []
    
    def test_get_post_likes_with_data(self, client):
        """Testa listagem de likes de um post com dados"""
        user1, post = self.setup_user_and_post(client)
        user2 = self.setup_user(client)
        user3 = self.setup_user(client)
        
        # Criar likes de diferentes usuários
        like_data = {
            "post_id": post["id"]
        }
        
        users = [user1, user2, user3]
        for user in users:
            client.post(f"/likes/?user_id={user['id']}", json=like_data)
        
        response = client.get(f"/posts/{post['id']}/likes")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data) == 3
        
        # Verificar se todos os likes estão presentes
        user_ids = [like["user_id"] for like in data]
        for user in users:
            assert user["id"] in user_ids
        
        # Verificar estrutura dos likes
        for like in data:
            assert "user" in like
            assert "post_id" in like
            assert like["post_id"] == post["id"]
    
    def test_get_post_likes_post_not_found(self, client):
        """Testa listagem de likes de um post inexistente"""
        response = client.get("/posts/999/likes")
        assert response.status_code == 404
        assert "Post não encontrado" in response.json()["detail"]
    
    def test_like_integration_with_post_count(self, client):
        """Testa integração dos likes com contagem nos posts"""
        user1, post = self.setup_user_and_post(client)
        user2 = self.setup_user(client)
        user3 = self.setup_user(client)
        
        # Verificar post sem likes
        response = client.get(f"/posts/{post['id']}")
        assert response.status_code == 200
        assert response.json()["likes_count"] == 0
        
        # Adicionar likes
        like_data = {
            "post_id": post["id"]
        }
        
        users = [user1, user2, user3]
        for user in users:
            client.post(f"/likes/?user_id={user['id']}", json=like_data)
        
        # Verificar contagem de likes no post
        response = client.get(f"/posts/{post['id']}")
        assert response.status_code == 200
        data = response.json()
        assert data["likes_count"] == 3
        assert len(data["likes"]) == 3
        
        # Remover um like
        client.delete(f"/posts/{post['id']}/likes?user_id={user1['id']}")
        
        # Verificar contagem atualizada
        response = client.get(f"/posts/{post['id']}")
        assert response.status_code == 200
        data = response.json()
        assert data["likes_count"] == 2
        assert len(data["likes"]) == 2
    
    def test_multiple_posts_likes(self, client):
        """Testa likes em múltiplos posts"""
        user1, post1 = self.setup_user_and_post(client)
        
        # Criar segundo post
        post2_data = {
            "title": fake.sentence(nb_words=4),
            "content": fake.text(max_nb_chars=500)
        }
        post2_response = client.post(f"/posts/?user_id={user1['id']}", json=post2_data)
        post2 = post2_response.json()
        
        user2 = self.setup_user(client)
        
        # User1 curte post1
        like1_data = {"post_id": post1["id"]}
        response1 = client.post(f"/likes/?user_id={user1['id']}", json=like1_data)
        assert response1.status_code == 200
        
        # User2 curte post2
        like2_data = {"post_id": post2["id"]}
        response2 = client.post(f"/likes/?user_id={user2['id']}", json=like2_data)
        assert response2.status_code == 200
        
        # User2 curte post1 também
        response3 = client.post(f"/likes/?user_id={user2['id']}", json=like1_data)
        assert response3.status_code == 200
        
        # Verificar likes do post1 (deve ter 2 likes)
        response = client.get(f"/posts/{post1['id']}/likes")
        assert response.status_code == 200
        assert len(response.json()) == 2
        
        # Verificar likes do post2 (deve ter 1 like)
        response = client.get(f"/posts/{post2['id']}/likes")
        assert response.status_code == 200
        assert len(response.json()) == 1
