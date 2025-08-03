import pytest
from faker import Faker
from conftest import client, db

fake = Faker('pt_BR')

class TestUserRoutes:
    
    def test_root_endpoint(self, client):
        """Testa o endpoint raiz"""
        response = client.get("/")
        assert response.status_code == 200
        assert response.json() == {"message": "Bem-vindo ao Blog API com FastAPI e SQLite!"}
    
    def test_create_user_success(self, client):
        """Testa criação de usuário com sucesso"""
        user_data = {
            "username": fake.user_name(),
            "email": fake.email()
        }
        
        response = client.post("/users/", json=user_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["username"] == user_data["username"]
        assert data["email"] == user_data["email"]
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data
    
    def test_create_user_duplicate_username(self, client):
        """Testa criação de usuário com username duplicado"""
        username = fake.user_name()
        user_data1 = {
            "username": username,
            "email": fake.email()
        }
        user_data2 = {
            "username": username,
            "email": fake.email()
        }
        
        # Criar primeiro usuário
        response1 = client.post("/users/", json=user_data1)
        assert response1.status_code == 200
        
        # Tentar criar segundo usuário com mesmo username
        response2 = client.post("/users/", json=user_data2)
        assert response2.status_code == 400
        assert "Username já cadastrado" in response2.json()["detail"]
    
    def test_create_user_duplicate_email(self, client):
        """Testa criação de usuário com email duplicado"""
        email = fake.email()
        user_data1 = {
            "username": fake.user_name(),
            "email": email
        }
        user_data2 = {
            "username": fake.user_name(),
            "email": email
        }
        
        # Criar primeiro usuário
        response1 = client.post("/users/", json=user_data1)
        assert response1.status_code == 200
        
        # Tentar criar segundo usuário com mesmo email
        response2 = client.post("/users/", json=user_data2)
        assert response2.status_code == 400
        assert "Email já cadastrado" in response2.json()["detail"]
    
    def test_get_users_empty(self, client):
        """Testa listagem de usuários quando não há usuários"""
        response = client.get("/users/")
        assert response.status_code == 200
        assert response.json() == []
    
    def test_get_users_with_data(self, client):
        """Testa listagem de usuários com dados"""
        # Criar alguns usuários
        users_data = []
        for _ in range(3):
            user_data = {
                "username": fake.user_name(),
                "email": fake.email()
            }
            users_data.append(user_data)
            client.post("/users/", json=user_data)
        
        response = client.get("/users/")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data) == 3
        
        # Verificar se todos os usuários estão presentes
        usernames = [user["username"] for user in data]
        for user_data in users_data:
            assert user_data["username"] in usernames
    
    def test_get_user_by_id_success(self, client):
        """Testa busca de usuário por ID com sucesso"""
        # Criar usuário
        user_data = {
            "username": fake.user_name(),
            "email": fake.email()
        }
        create_response = client.post("/users/", json=user_data)
        created_user = create_response.json()
        
        # Buscar usuário por ID
        response = client.get(f"/users/{created_user['id']}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["id"] == created_user["id"]
        assert data["username"] == user_data["username"]
        assert data["email"] == user_data["email"]
        assert "posts" in data
        assert isinstance(data["posts"], list)
    
    def test_get_user_by_id_not_found(self, client):
        """Testa busca de usuário por ID inexistente"""
        response = client.get("/users/999")
        assert response.status_code == 404
        assert "Usuário não encontrado" in response.json()["detail"]
    
    def test_update_user_success(self, client):
        """Testa atualização de usuário com sucesso"""
        # Criar usuário
        user_data = {
            "username": fake.user_name(),
            "email": fake.email()
        }
        create_response = client.post("/users/", json=user_data)
        created_user = create_response.json()
        
        # Atualizar usuário
        update_data = {
            "username": fake.user_name(),
            "email": fake.email()
        }
        response = client.put(f"/users/{created_user['id']}", json=update_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["username"] == update_data["username"]
        assert data["email"] == update_data["email"]
        assert data["id"] == created_user["id"]
    
    def test_update_user_partial(self, client):
        """Testa atualização parcial de usuário"""
        # Criar usuário
        user_data = {
            "username": fake.user_name(),
            "email": fake.email()
        }
        create_response = client.post("/users/", json=user_data)
        created_user = create_response.json()
        
        # Atualizar apenas username
        update_data = {
            "username": fake.user_name()
        }
        response = client.put(f"/users/{created_user['id']}", json=update_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["username"] == update_data["username"]
        assert data["email"] == user_data["email"]  # Email deve permanecer o mesmo
    
    def test_update_user_not_found(self, client):
        """Testa atualização de usuário inexistente"""
        update_data = {
            "username": fake.user_name()
        }
        response = client.put("/users/999", json=update_data)
        assert response.status_code == 404
        assert "Usuário não encontrado" in response.json()["detail"]
    
    def test_delete_user_success(self, client):
        """Testa deleção de usuário com sucesso"""
        # Criar usuário
        user_data = {
            "username": fake.user_name(),
            "email": fake.email()
        }
        create_response = client.post("/users/", json=user_data)
        created_user = create_response.json()
        
        # Deletar usuário
        response = client.delete(f"/users/{created_user['id']}")
        assert response.status_code == 200
        assert "Usuário deletado com sucesso" in response.json()["message"]
        
        # Verificar se usuário foi deletado
        get_response = client.get(f"/users/{created_user['id']}")
        assert get_response.status_code == 404
    
    def test_delete_user_not_found(self, client):
        """Testa deleção de usuário inexistente"""
        response = client.delete("/users/999")
        assert response.status_code == 404
        assert "Usuário não encontrado" in response.json()["detail"]
    
    def test_get_users_pagination(self, client):
        """Testa paginação na listagem de usuários"""
        # Criar 5 usuários
        for _ in range(5):
            user_data = {
                "username": fake.user_name(),
                "email": fake.email()
            }
            client.post("/users/", json=user_data)
        
        # Testar paginação
        response = client.get("/users/?skip=2&limit=2")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data) == 2
