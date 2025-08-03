import pytest
from faker import Faker
from conftest import client, db

fake = Faker('pt_BR')

class TestPostRoutes:
    
    def setup_user(self, client):
        """Helper para criar um usuário para os testes"""
        user_data = {
            "username": fake.user_name(),
            "email": fake.email()
        }
        response = client.post("/users/", json=user_data)
        return response.json()
    
    def test_create_post_success(self, client):
        """Testa criação de post com sucesso"""
        # Criar usuário primeiro
        user = self.setup_user(client)
        
        post_data = {
            "title": fake.sentence(nb_words=4),
            "content": fake.text(max_nb_chars=500)
        }
        
        response = client.post(f"/posts/?user_id={user['id']}", json=post_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["title"] == post_data["title"]
        assert data["content"] == post_data["content"]
        assert data["user_id"] == user["id"]
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data
        assert "author" in data
        assert data["author"]["username"] == user["username"]
        assert data["likes_count"] == 0
    
    def test_create_post_user_not_found(self, client):
        """Testa criação de post com usuário inexistente"""
        post_data = {
            "title": fake.sentence(nb_words=4),
            "content": fake.text(max_nb_chars=500)
        }
        
        response = client.post("/posts/?user_id=999", json=post_data)
        assert response.status_code == 404
        assert "Usuário não encontrado" in response.json()["detail"]
    
    def test_get_posts_empty(self, client):
        """Testa listagem de posts quando não há posts"""
        response = client.get("/posts/")
        assert response.status_code == 200
        assert response.json() == []
    
    def test_get_posts_with_data(self, client):
        """Testa listagem de posts com dados"""
        # Criar usuário
        user = self.setup_user(client)
        
        # Criar alguns posts
        posts_data = []
        for _ in range(3):
            post_data = {
                "title": fake.sentence(nb_words=4),
                "content": fake.text(max_nb_chars=500)
            }
            posts_data.append(post_data)
            client.post(f"/posts/?user_id={user['id']}", json=post_data)
        
        response = client.get("/posts/")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data) == 3
        
        # Verificar se todos os posts estão presentes
        titles = [post["title"] for post in data]
        for post_data in posts_data:
            assert post_data["title"] in titles
        
        # Verificar estrutura dos posts
        for post in data:
            assert "author" in post
            assert "likes_count" in post
            assert post["likes_count"] == 0
    
    def test_get_post_by_id_success(self, client):
        """Testa busca de post por ID com sucesso"""
        # Criar usuário e post
        user = self.setup_user(client)
        post_data = {
            "title": fake.sentence(nb_words=4),
            "content": fake.text(max_nb_chars=500)
        }
        create_response = client.post(f"/posts/?user_id={user['id']}", json=post_data)
        created_post = create_response.json()
        
        # Buscar post por ID
        response = client.get(f"/posts/{created_post['id']}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["id"] == created_post["id"]
        assert data["title"] == post_data["title"]
        assert data["content"] == post_data["content"]
        assert "likes" in data
        assert isinstance(data["likes"], list)
        assert data["likes_count"] == 0
    
    def test_get_post_by_id_not_found(self, client):
        """Testa busca de post por ID inexistente"""
        response = client.get("/posts/999")
        assert response.status_code == 404
        assert "Post não encontrado" in response.json()["detail"]
    
    def test_update_post_success(self, client):
        """Testa atualização de post com sucesso"""
        # Criar usuário e post
        user = self.setup_user(client)
        post_data = {
            "title": fake.sentence(nb_words=4),
            "content": fake.text(max_nb_chars=500)
        }
        create_response = client.post(f"/posts/?user_id={user['id']}", json=post_data)
        created_post = create_response.json()
        
        # Atualizar post
        update_data = {
            "title": fake.sentence(nb_words=4),
            "content": fake.text(max_nb_chars=500)
        }
        response = client.put(f"/posts/{created_post['id']}?user_id={user['id']}", json=update_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["title"] == update_data["title"]
        assert data["content"] == update_data["content"]
        assert data["id"] == created_post["id"]
    
    def test_update_post_partial(self, client):
        """Testa atualização parcial de post"""
        # Criar usuário e post
        user = self.setup_user(client)
        post_data = {
            "title": fake.sentence(nb_words=4),
            "content": fake.text(max_nb_chars=500)
        }
        create_response = client.post(f"/posts/?user_id={user['id']}", json=post_data)
        created_post = create_response.json()
        
        # Atualizar apenas título
        update_data = {
            "title": fake.sentence(nb_words=4)
        }
        response = client.put(f"/posts/{created_post['id']}?user_id={user['id']}", json=update_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["title"] == update_data["title"]
        assert data["content"] == post_data["content"]  # Conteúdo deve permanecer o mesmo
    
    def test_update_post_not_found(self, client):
        """Testa atualização de post inexistente"""
        user = self.setup_user(client)
        update_data = {
            "title": fake.sentence(nb_words=4)
        }
        response = client.put(f"/posts/999?user_id={user['id']}", json=update_data)
        assert response.status_code == 404
        assert "Post não encontrado" in response.json()["detail"]
    
    def test_update_post_unauthorized(self, client):
        """Testa atualização de post por usuário não autorizado"""
        # Criar dois usuários
        user1 = self.setup_user(client)
        user2 = self.setup_user(client)
        
        # Criar post com user1
        post_data = {
            "title": fake.sentence(nb_words=4),
            "content": fake.text(max_nb_chars=500)
        }
        create_response = client.post(f"/posts/?user_id={user1['id']}", json=post_data)
        created_post = create_response.json()
        
        # Tentar atualizar com user2
        update_data = {
            "title": fake.sentence(nb_words=4)
        }
        response = client.put(f"/posts/{created_post['id']}?user_id={user2['id']}", json=update_data)
        assert response.status_code == 403
        assert "Não autorizado a editar este post" in response.json()["detail"]
    
    def test_delete_post_success(self, client):
        """Testa deleção de post com sucesso"""
        # Criar usuário e post
        user = self.setup_user(client)
        post_data = {
            "title": fake.sentence(nb_words=4),
            "content": fake.text(max_nb_chars=500)
        }
        create_response = client.post(f"/posts/?user_id={user['id']}", json=post_data)
        created_post = create_response.json()
        
        # Deletar post
        response = client.delete(f"/posts/{created_post['id']}?user_id={user['id']}")
        assert response.status_code == 200
        assert "Post deletado com sucesso" in response.json()["message"]
        
        # Verificar se post foi deletado
        get_response = client.get(f"/posts/{created_post['id']}")
        assert get_response.status_code == 404
    
    def test_delete_post_not_found(self, client):
        """Testa deleção de post inexistente"""
        user = self.setup_user(client)
        response = client.delete(f"/posts/999?user_id={user['id']}")
        assert response.status_code == 404
        assert "Post não encontrado" in response.json()["detail"]
    
    def test_delete_post_unauthorized(self, client):
        """Testa deleção de post por usuário não autorizado"""
        # Criar dois usuários
        user1 = self.setup_user(client)
        user2 = self.setup_user(client)
        
        # Criar post com user1
        post_data = {
            "title": fake.sentence(nb_words=4),
            "content": fake.text(max_nb_chars=500)
        }
        create_response = client.post(f"/posts/?user_id={user1['id']}", json=post_data)
        created_post = create_response.json()
        
        # Tentar deletar com user2
        response = client.delete(f"/posts/{created_post['id']}?user_id={user2['id']}")
        assert response.status_code == 403
        assert "Não autorizado a deletar este post" in response.json()["detail"]
    
    def test_get_posts_pagination(self, client):
        """Testa paginação na listagem de posts"""
        # Criar usuário
        user = self.setup_user(client)
        
        # Criar 5 posts
        for _ in range(5):
            post_data = {
                "title": fake.sentence(nb_words=4),
                "content": fake.text(max_nb_chars=500)
            }
            client.post(f"/posts/?user_id={user['id']}", json=post_data)
        
        # Testar paginação
        response = client.get("/posts/?skip=2&limit=2")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data) == 2
