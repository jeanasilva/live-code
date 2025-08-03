# FastAPI Blog API com SQLite

Este é um projeto FastAPI configurado com SQLite que implementa um sistema de blog com usuários, posts e sistema de likes.

## Instalação

1. Instale as dependências:
```bash
pip install -r requirements.txt
```

## Executar o projeto

```bash
python main.py
```

Ou usando uvicorn diretamente:
```bash
uvicorn main:app --reload
```

O servidor estará disponível em: http://localhost:8000

## Documentação da API

Acesse a documentação interativa em:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Estrutura do Banco de Dados

### Tabela Users
- `id` (Primary Key)
- `username` (Unique)
- `email` (Unique)
- `created_at`
- `updated_at`

### Tabela Posts
- `id` (Primary Key)
- `title`
- `content`
- `user_id` (Foreign Key -> Users)
- `created_at`
- `updated_at`

### Tabela Likes
- `id` (Primary Key)
- `user_id` (Foreign Key -> Users)
- `post_id` (Foreign Key -> Posts)
- `created_at`

## Endpoints disponíveis

### Usuários
- `GET /` - Mensagem de boas-vindas
- `POST /users/` - Criar um novo usuário
- `GET /users/` - Listar usuários (com paginação básica)
- `GET /users/paginated` - Listar usuários com paginação completa
- `GET /users/{user_id}` - Obter usuário com posts, likes dados e estatísticas completas
- `GET /users/{user_id}/stats` - Estatísticas completas do usuário
- `GET /users/{user_id}/posts/paginated` - Posts do usuário com paginação
- `PUT /users/{user_id}` - Atualizar um usuário
- `DELETE /users/{user_id}` - Deletar um usuário

### Posts
- `POST /posts/?user_id={user_id}` - Criar um novo post
- `GET /posts/` - Listar posts (com paginação básica)
- `GET /posts/paginated` - Listar posts com paginação completa e ordenação
- `GET /posts/{post_id}` - Obter um post específico com likes
- `PUT /posts/{post_id}?user_id={user_id}` - Atualizar um post
- `DELETE /posts/{post_id}?user_id={user_id}` - Deletar um post

### Likes
- `POST /likes/?user_id={user_id}` - Curtir um post
- `DELETE /likes/{like_id}?user_id={user_id}` - Remover um like específico
- `DELETE /posts/{post_id}/likes?user_id={user_id}` - Descurtir um post
- `GET /posts/{post_id}/likes` - Listar likes de um post

### Rankings e Estatísticas
- `GET /users/top-liked` - Ranking de usuários que mais receberam likes
- `GET /users/most-active` - Ranking de usuários mais ativos (mais posts)
- `GET /posts/most-liked` - Ranking de posts mais curtidos
- `GET /analytics/overview` - Visão geral das estatísticas da plataforma

## Paginação

Todos os endpoints de listagem suportam paginação:

### Paginação Básica
```
GET /users/?skip=0&limit=50
GET /posts/?skip=100&limit=25
```

### Paginação Completa
```
GET /users/paginated?page=1&per_page=50
GET /posts/paginated?page=2&per_page=25&order_by=likes_count&order_dir=desc
```

## Popular o Banco com Dados de Teste

Para criar dados de teste usando Faker:

```bash
# Criar dados completos (1000 usuários, 1M posts, milhões de likes)
# ⚠️ ATENÇÃO: Este processo pode levar muito tempo!
python populate_db.py

# Criar dados de amostra (50 usuários, posts variados)
python populate_db.py --sample
```

### Estrutura dos Dados Criados

**Dados Completos:**
- 1.000 usuários
- 1.000.000 posts (1000 posts por usuário)
- Milhões de likes (0-100 likes por post)

**Dados de Amostra:**
- 50 usuários
- ~250 posts (3-8 posts por usuário)
- ~2.500 likes (0-15 likes por post)

## Exemplos de Uso

### Criar um usuário
```json
POST /users/
{
  "username": "joao123",
  "email": "joao@email.com"
}
```

### Criar um post
```json
POST /posts/?user_id=1
{
  "title": "Meu primeiro post",
  "content": "Este é o conteúdo do meu primeiro post!"
}
```

### Curtir um post
```json
POST /likes/?user_id=1
{
  "post_id": 1
}
```

### Obter usuário completo com posts e likes
```
GET /users/1
```
**Retorna:**
```json
{
  "id": 1,
  "username": "user_0001_joao",
  "email": "user0001@example.com", 
  "created_at": "2023-01-01T10:00:00",
  "updated_at": "2023-01-01T10:00:00",
  "total_posts": 1000,
  "total_likes_received": 45230,
  "total_likes_given": 892,
  "posts": [
    {
      "id": 1,
      "title": "Meu primeiro post",
      "content": "Conteúdo...",
      "likes_count": 45,
      "created_at": "2023-01-01T10:00:00"
    }
  ],
  "likes_given": [
    {
      "id": 1,
      "post_id": 123,
      "created_at": "2023-01-01T11:00:00",
      "user": {...}
    }
  ]
}
```

### Obter estatísticas de usuário
```
GET /users/1/stats
```

### Buscar posts com paginação e ordenação
```
GET /posts/paginated?page=1&per_page=20&order_by=likes_count&order_dir=desc
```

### Ranking dos usuários mais curtidos
```
GET /users/top-liked?limit=10
```

### Visão geral das estatísticas
```
GET /analytics/overview
```

## Estrutura do projeto

- `main.py` - Arquivo principal com as rotas da API
- `database.py` - Configuração do banco de dados SQLite e modelos
- `schemas.py` - Schemas Pydantic para validação de dados
- `requirements.txt` - Dependências do projeto
- `populate_db.py` - Script para popular o banco com dados de teste usando Faker
- `conftest.py` - Configuração dos testes
- `test_*.py` - Arquivos de teste para diferentes módulos
