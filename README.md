# FastAPI com SQLite

Este é um projeto FastAPI configurado com SQLite como banco de dados.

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

## Endpoints disponíveis

- `GET /` - Mensagem de boas-vindas
- `POST /users/` - Criar um novo usuário
- `GET /users/` - Listar todos os usuários
- `GET /users/{user_id}` - Obter um usuário específico
- `DELETE /users/{user_id}` - Deletar um usuário

## Estrutura do projeto

- `main.py` - Arquivo principal com as rotas da API
- `database.py` - Configuração do banco de dados SQLite e modelos
- `schemas.py` - Schemas Pydantic para validação de dados
- `requirements.txt` - Dependências do projeto
