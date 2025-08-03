from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from database import get_db, User, Post, Like
from schemas import (
    UserCreate, UserResponse, UserUpdate, UserWithPosts, UserWithPostsAndLikes, UserWithRelationships,
    PostCreate, PostResponse, PostUpdate, PostWithLikes, PostSimple,
    LikeCreate, LikeResponse
)
from typing import List, Optional
from pydantic import BaseModel

app = FastAPI(title="FastAPI Blog API com SQLite - Blog", version="1.0.0")

# Schemas para estatísticas
class UserStats(BaseModel):
    id: int
    username: str
    email: str
    total_posts: int
    total_likes_received: int
    posts: List[PostResponse] = []
    
    class Config:
        from_attributes = True

class PostStats(BaseModel):
    id: int
    title: str
    content: str
    user_id: int
    created_at: str
    likes_count: int
    author: UserResponse
    recent_likes: List[LikeResponse] = []
    
    class Config:
        from_attributes = True

class PaginationResponse(BaseModel):
    items: List
    total: int
    page: int
    per_page: int
    pages: int
    has_next: bool
    has_prev: bool

@app.get("/")
async def root():
    return {"message": "Bem-vindo ao Blog API com FastAPI e SQLite!"}

# === ROTAS DE USUÁRIO ===

@app.post("/users/", response_model=UserResponse)
async def create_user(user: UserCreate, db: Session = Depends(get_db)):
    # Verificar se o username já existe
    db_user = db.query(User).filter(User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username já cadastrado")
    
    # Verificar se o email já existe
    db_email = db.query(User).filter(User.email == user.email).first()
    if db_email:
        raise HTTPException(status_code=400, detail="Email já cadastrado")
    
    # Criar novo usuário
    db_user = User(username=user.username, email=user.email)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.get("/users/", response_model=List[UserResponse])
async def get_users(
    skip: int = Query(0, ge=0, description="Número de registros para pular"),
    limit: int = Query(100, ge=1, le=1000, description="Número máximo de registros"),
    db: Session = Depends(get_db)
):
    users = db.query(User).offset(skip).limit(limit).all()
    return users

@app.get("/users/paginated")
async def get_users_paginated(
    page: int = Query(1, ge=1, description="Número da página"),
    per_page: int = Query(50, ge=1, le=1000, description="Registros por página"),
    db: Session = Depends(get_db)
):
    """Endpoint com paginação completa para usuários"""
    offset = (page - 1) * per_page
    
    # Contar total de usuários
    total = db.query(User).count()
    
    # Buscar usuários da página
    users = db.query(User).offset(offset).limit(per_page).all()
    
    # Calcular informações de paginação
    pages = (total + per_page - 1) // per_page
    has_next = page < pages
    has_prev = page > 1
    
    return {
        "items": users,
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": pages,
        "has_next": has_next,
        "has_prev": has_prev
    }

@app.get("/users/with-relationships")
async def get_users_with_relationships(
    page: int = Query(1, ge=1, description="Número da página"),
    per_page: int = Query(10, ge=1, le=50, description="Usuários por página"),
    include_posts: bool = Query(True, description="Incluir posts dos usuários"),
    include_likes: bool = Query(True, description="Incluir likes dados pelos usuários"),
    posts_limit: int = Query(5, ge=1, le=1000, description="Limite de posts por usuário"),
    likes_limit: int = Query(5, ge=1, le=1000, description="Limite de likes por usuário"),
    db: Session = Depends(get_db)
):
    """Lista usuários com suas postagens e likes - OTIMIZADO com paginação e queries eficientes"""
    
    # Calcular offset
    offset = (page - 1) * per_page
    
    # Buscar usuários com paginação
    users_query = db.query(User).offset(offset).limit(per_page)
    users = users_query.all()
    
    if not users:
        return {
            "items": [],
            "total": 0,
            "page": page,
            "per_page": per_page,
            "pages": 0,
            "has_next": False,
            "has_prev": False
        }
    
    user_ids = [user.id for user in users]
    
    # Query otimizada para estatísticas de todos os usuários de uma vez
    posts_stats = db.query(
        Post.user_id,
        func.count(Post.id).label('total_posts')
    ).filter(Post.user_id.in_(user_ids)).group_by(Post.user_id).all()
    
    likes_received_stats = db.query(
        Post.user_id,
        func.count(Like.id).label('total_likes_received')
    ).join(Like, Post.id == Like.post_id)\
     .filter(Post.user_id.in_(user_ids))\
     .group_by(Post.user_id).all()
    
    likes_given_stats = db.query(
        Like.user_id,
        func.count(Like.id).label('total_likes_given')
    ).filter(Like.user_id.in_(user_ids)).group_by(Like.user_id).all()
    
    # Converter para dicionários para acesso rápido
    posts_stats_dict = {stat.user_id: stat.total_posts for stat in posts_stats}
    likes_received_dict = {stat.user_id: stat.total_likes_received for stat in likes_received_stats}
    likes_given_dict = {stat.user_id: stat.total_likes_given for stat in likes_given_stats}
    
    # Buscar posts em batch se solicitado
    posts_dict = {}
    if include_posts:
        posts_query = db.query(Post)\
            .filter(Post.user_id.in_(user_ids))\
            .order_by(Post.user_id, desc(Post.created_at))
        
        # Usar window function para limitar posts por usuário de forma eficiente
        from sqlalchemy import text
        posts_with_row_num = db.execute(text(f"""
            SELECT p.*, 
                   ROW_NUMBER() OVER (PARTITION BY p.user_id ORDER BY p.created_at DESC) as rn
            FROM posts p 
            WHERE p.user_id IN ({','.join(map(str, user_ids))})
        """)).fetchall()
        
        # Extrair IDs dos posts para buscar likes em batch
        post_ids = [post_row.id for post_row in posts_with_row_num if post_row.rn <= posts_limit]
        
        # Buscar contagem de likes para todos os posts de uma vez
        likes_counts_query = db.query(
            Like.post_id,
            func.count(Like.id).label('likes_count')
        ).filter(Like.post_id.in_(post_ids)).group_by(Like.post_id).all()
        
        # Converter para dicionário para acesso rápido
        likes_counts_dict = {row.post_id: row.likes_count for row in likes_counts_query}
        
        # Filtrar apenas os posts dentro do limite e organizar por usuário
        for post_row in posts_with_row_num:
            if post_row.rn <= posts_limit:
                user_id = post_row.user_id
                if user_id not in posts_dict:
                    posts_dict[user_id] = []
                
                posts_dict[user_id].append({
                    'id': post_row.id,
                    'title': post_row.title,
                    'content': post_row.content,
                    'user_id': post_row.user_id,
                    'created_at': post_row.created_at,
                    'updated_at': post_row.updated_at,
                    'likes_count': likes_counts_dict.get(post_row.id, 0)
                })
    
    # Buscar likes dados em batch se solicitado
    likes_dict = {}
    if include_likes:
        likes_with_row_num = db.execute(text(f"""
            SELECT l.*, u.username, u.email, u.created_at as user_created_at, u.updated_at as user_updated_at,
                   ROW_NUMBER() OVER (PARTITION BY l.user_id ORDER BY l.created_at DESC) as rn
            FROM likes l 
            JOIN users u ON l.user_id = u.id
            WHERE l.user_id IN ({','.join(map(str, user_ids))})
        """)).fetchall()
        
        for like_row in likes_with_row_num:
            if like_row.rn <= likes_limit:
                user_id = like_row.user_id
                if user_id not in likes_dict:
                    likes_dict[user_id] = []
                
                likes_dict[user_id].append({
                    'id': like_row.id,
                    'user_id': like_row.user_id,
                    'post_id': like_row.post_id,
                    'created_at': like_row.created_at,
                    'user': {
                        'id': like_row.user_id,
                        'username': like_row.username,
                        'email': like_row.email,
                        'created_at': like_row.user_created_at,
                        'updated_at': like_row.user_updated_at
                    }
                })
    
    # Montar resultado final
    result = []
    for user in users:
        user_data = {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "created_at": user.created_at,
            "updated_at": user.updated_at,
            "total_posts": posts_stats_dict.get(user.id, 0),
            "total_likes_received": likes_received_dict.get(user.id, 0),
            "total_likes_given": likes_given_dict.get(user.id, 0),
            "posts": posts_dict.get(user.id, []) if include_posts else [],
            "likes_given": likes_dict.get(user.id, []) if include_likes else []
        }
        result.append(user_data)
    
    # Calcular informações de paginação
    total_users = db.query(User).count()
    pages = (total_users + per_page - 1) // per_page
    has_next = page < pages
    has_prev = page > 1
    
    return {
        "items": result,
        "total": total_users,
        "page": page,
        "per_page": per_page,
        "pages": pages,
        "has_next": has_next,
        "has_prev": has_prev,
        "performance_info": {
            "users_returned": len(result),
            "include_posts": include_posts,
            "include_likes": include_likes,
            "posts_per_user": posts_limit,
            "likes_per_user": likes_limit
        }
    }

@app.get("/users/{user_id}", response_model=UserWithRelationships)
async def get_user(user_id: int, db: Session = Depends(get_db)):
    """Obtém informações completas de um usuário com posts e likes"""
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    # Contar posts do usuário
    total_posts = db.query(Post).filter(Post.user_id == user_id).count()
    
    # Contar likes recebidos em todos os posts do usuário
    total_likes_received = db.query(Like).join(Post).filter(Post.user_id == user_id).count()
    
    # Contar likes dados pelo usuário
    total_likes_given = db.query(Like).filter(Like.user_id == user_id).count()
    
    # Buscar posts com contagem de likes (limitando a 50 posts mais recentes para performance)
    posts = db.query(Post)\
        .filter(Post.user_id == user_id)\
        .order_by(desc(Post.created_at))\
        .limit(50)\
        .all()
    
    for post in posts:
        post.likes_count = len(post.likes)
    
    # Buscar likes dados pelo usuário (últimos 100)
    likes_given = db.query(Like)\
        .filter(Like.user_id == user_id)\
        .order_by(desc(Like.created_at))\
        .limit(100)\
        .all()
    
    return UserWithRelationships(
        id=user.id,
        username=user.username,
        email=user.email,
        created_at=user.created_at,
        updated_at=user.updated_at,
        total_posts=total_posts,
        total_likes_received=total_likes_received,
        total_likes_given=total_likes_given,
        posts=[PostSimple(
            id=post.id,
            title=post.title,
            content=post.content,
            user_id=post.user_id,
            created_at=post.created_at,
            updated_at=post.updated_at,
            likes_count=post.likes_count
        ) for post in posts],
        likes_given=likes_given
    )

@app.put("/users/{user_id}", response_model=UserResponse)
async def update_user(user_id: int, user_update: UserUpdate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    # Atualizar campos fornecidos
    update_data = user_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)
    
    db.commit()
    db.refresh(user)
    return user

@app.delete("/users/{user_id}")
async def delete_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    db.delete(user)
    db.commit()
    return {"message": "Usuário deletado com sucesso"}

# === ROTAS DE POST ===

@app.post("/posts/", response_model=PostResponse)
async def create_post(post: PostCreate, user_id: int, db: Session = Depends(get_db)):
    # Verificar se o usuário existe
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    # Criar novo post
    db_post = Post(title=post.title, content=post.content, user_id=user_id)
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    
    # Adicionar contagem de likes
    db_post.likes_count = 0
    
    return db_post

@app.get("/posts/", response_model=List[PostResponse])
async def get_posts(
    skip: int = Query(0, ge=0, description="Número de registros para pular"),
    limit: int = Query(100, ge=1, le=1000, description="Número máximo de registros"),
    db: Session = Depends(get_db)
):
    posts = db.query(Post).offset(skip).limit(limit).all()
    
    # Adicionar contagem de likes para cada post
    for post in posts:
        post.likes_count = len(post.likes)
    
    return posts

@app.get("/posts/paginated")
async def get_posts_paginated(
    page: int = Query(1, ge=1, description="Número da página"),
    per_page: int = Query(50, ge=1, le=1000, description="Registros por página"),
    order_by: str = Query("created_at", description="Campo para ordenação (created_at, likes_count, title)"),
    order_dir: str = Query("desc", description="Direção da ordenação (asc, desc)"),
    db: Session = Depends(get_db)
):
    """Endpoint com paginação completa para posts"""
    offset = (page - 1) * per_page
    
    # Contar total de posts
    total = db.query(Post).count()
    
    # Construir query com ordenação
    query = db.query(Post)
    
    if order_by == "likes_count":
        # Ordenar por contagem de likes
        likes_subquery = db.query(
            Like.post_id,
            func.count(Like.id).label('likes_count')
        ).group_by(Like.post_id).subquery()
        
        query = query.outerjoin(likes_subquery, Post.id == likes_subquery.c.post_id)
        if order_dir == "desc":
            query = query.order_by(desc(func.coalesce(likes_subquery.c.likes_count, 0)))
        else:
            query = query.order_by(func.coalesce(likes_subquery.c.likes_count, 0))
    elif order_by == "title":
        if order_dir == "desc":
            query = query.order_by(desc(Post.title))
        else:
            query = query.order_by(Post.title)
    else:  # created_at (default)
        if order_dir == "desc":
            query = query.order_by(desc(Post.created_at))
        else:
            query = query.order_by(Post.created_at)
    
    # Buscar posts da página
    posts = query.offset(offset).limit(per_page).all()
    
    # Adicionar contagem de likes
    for post in posts:
        post.likes_count = len(post.likes)
    
    # Calcular informações de paginação
    pages = (total + per_page - 1) // per_page
    has_next = page < pages
    has_prev = page > 1
    
    return {
        "items": posts,
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": pages,
        "has_next": has_next,
        "has_prev": has_prev,
        "order_by": order_by,
        "order_dir": order_dir
    }

@app.get("/posts/{post_id}", response_model=PostWithLikes)
async def get_post(post_id: int, db: Session = Depends(get_db)):
    post = db.query(Post).filter(Post.id == post_id).first()
    if post is None:
        raise HTTPException(status_code=404, detail="Post não encontrado")
    
    post.likes_count = len(post.likes)
    return post

@app.put("/posts/{post_id}", response_model=PostResponse)
async def update_post(post_id: int, post_update: PostUpdate, user_id: int, db: Session = Depends(get_db)):
    post = db.query(Post).filter(Post.id == post_id).first()
    if post is None:
        raise HTTPException(status_code=404, detail="Post não encontrado")
    
    # Verificar se o usuário é o autor do post
    if post.user_id != user_id:
        raise HTTPException(status_code=403, detail="Não autorizado a editar este post")
    
    # Atualizar campos fornecidos
    update_data = post_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(post, field, value)
    
    db.commit()
    db.refresh(post)
    
    post.likes_count = len(post.likes)
    return post

@app.delete("/posts/{post_id}")
async def delete_post(post_id: int, user_id: int, db: Session = Depends(get_db)):
    post = db.query(Post).filter(Post.id == post_id).first()
    if post is None:
        raise HTTPException(status_code=404, detail="Post não encontrado")
    
    # Verificar se o usuário é o autor do post
    if post.user_id != user_id:
        raise HTTPException(status_code=403, detail="Não autorizado a deletar este post")
    
    db.delete(post)
    db.commit()
    return {"message": "Post deletado com sucesso"}

# === ROTAS DE LIKE ===

@app.post("/likes/", response_model=LikeResponse)
async def create_like(like: LikeCreate, user_id: int, db: Session = Depends(get_db)):
    # Verificar se o usuário existe
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    # Verificar se o post existe
    post = db.query(Post).filter(Post.id == like.post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post não encontrado")
    
    # Verificar se o usuário já curtiu este post
    existing_like = db.query(Like).filter(
        Like.user_id == user_id, 
        Like.post_id == like.post_id
    ).first()
    if existing_like:
        raise HTTPException(status_code=400, detail="Usuário já curtiu este post")
    
    # Criar like
    db_like = Like(user_id=user_id, post_id=like.post_id)
    db.add(db_like)
    db.commit()
    db.refresh(db_like)
    
    return db_like

@app.delete("/likes/{like_id}")
async def delete_like(like_id: int, user_id: int, db: Session = Depends(get_db)):
    like = db.query(Like).filter(Like.id == like_id).first()
    if like is None:
        raise HTTPException(status_code=404, detail="Like não encontrado")
    
    # Verificar se o usuário é o dono do like
    if like.user_id != user_id:
        raise HTTPException(status_code=403, detail="Não autorizado a remover este like")
    
    db.delete(like)
    db.commit()
    return {"message": "Like removido com sucesso"}

@app.delete("/posts/{post_id}/likes")
async def unlike_post(post_id: int, user_id: int, db: Session = Depends(get_db)):
    """Remove like de um post específico pelo user_id e post_id"""
    like = db.query(Like).filter(
        Like.user_id == user_id, 
        Like.post_id == post_id
    ).first()
    
    if like is None:
        raise HTTPException(status_code=404, detail="Like não encontrado")
    
    db.delete(like)
    db.commit()
    return {"message": "Like removido com sucesso"}

@app.get("/posts/{post_id}/likes", response_model=List[LikeResponse])
async def get_post_likes(post_id: int, db: Session = Depends(get_db)):
    # Verificar se o post existe
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post não encontrado")
    
    likes = db.query(Like).filter(Like.post_id == post_id).all()
    return likes

# === NOVOS ENDPOINTS DE ESTATÍSTICAS E RELACIONAMENTOS ===

@app.get("/users/{user_id}/complete")
async def get_user_complete_info(
    user_id: int,
    include_posts: bool = Query(True, description="Incluir posts do usuário"),
    include_likes_given: bool = Query(True, description="Incluir likes dados pelo usuário"),
    posts_limit: int = Query(50, ge=1, le=1000, description="Limite de posts a retornar"),
    likes_limit: int = Query(20, ge=1, le=100, description="Limite de likes a retornar"),
    db: Session = Depends(get_db)
):
    """Obtém informações completas de um usuário com todos os relacionamentos"""
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    # Estatísticas básicas
    total_posts = db.query(Post).filter(Post.user_id == user_id).count()
    total_likes_received = db.query(Like).join(Post).filter(Post.user_id == user_id).count()
    total_likes_given = db.query(Like).filter(Like.user_id == user_id).count()
    
    result = {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "created_at": user.created_at,
        "updated_at": user.updated_at,
        "statistics": {
            "total_posts": total_posts,
            "total_likes_received": total_likes_received,
            "total_likes_given": total_likes_given
        }
    }
    
    # Incluir posts se solicitado
    if include_posts:
        posts_query = db.query(Post)\
            .filter(Post.user_id == user_id)\
            .order_by(desc(Post.created_at))\
            .limit(posts_limit)
        
        posts = posts_query.all()
        
        # Adicionar contagem de likes para cada post
        for post in posts:
            post.likes_count = len(post.likes)
        
        result["posts"] = posts
    
    # Incluir likes dados se solicitado
    if include_likes_given:
        likes_given = db.query(Like)\
            .filter(Like.user_id == user_id)\
            .order_by(desc(Like.created_at))\
            .limit(likes_limit)\
            .all()
        
        result["likes_given"] = likes_given
    
    return result
    """Obtém estatísticas completas de um usuário com relacionamentos"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    # Contar posts do usuário
    total_posts = db.query(Post).filter(Post.user_id == user_id).count()
    
    # Contar likes recebidos em todos os posts do usuário
    total_likes_received = db.query(Like).join(Post).filter(Post.user_id == user_id).count()
    
    # Buscar posts com contagem de likes
    posts = db.query(Post).filter(Post.user_id == user_id).all()
    for post in posts:
        post.likes_count = len(post.likes)
    
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "created_at": user.created_at,
        "updated_at": user.updated_at,
        "total_posts": total_posts,
        "total_likes_received": total_likes_received,
        "posts": posts
    }

@app.get("/users/top-liked")
async def get_top_liked_users(
    limit: int = Query(10, ge=1, le=100, description="Número de usuários no ranking"),
    db: Session = Depends(get_db)
):
    """Ranking dos usuários que mais receberam likes"""
    result = db.query(
        User.id,
        User.username,
        User.email,
        func.count(Like.id).label('total_likes')
    ).join(Post, User.id == Post.user_id)\
     .join(Like, Post.id == Like.post_id)\
     .group_by(User.id, User.username, User.email)\
     .order_by(desc(func.count(Like.id)))\
     .limit(limit)\
     .all()
    
    return [
        {
            "id": row.id,
            "username": row.username,
            "email": row.email,
            "total_likes": row.total_likes
        }
        for row in result
    ]

@app.get("/users/most-active")
async def get_most_active_users(
    limit: int = Query(10, ge=1, le=100, description="Número de usuários no ranking"),
    db: Session = Depends(get_db)
):
    """Ranking dos usuários mais ativos (mais posts)"""
    result = db.query(
        User.id,
        User.username,
        User.email,
        func.count(Post.id).label('total_posts')
    ).join(Post, User.id == Post.user_id)\
     .group_by(User.id, User.username, User.email)\
     .order_by(desc(func.count(Post.id)))\
     .limit(limit)\
     .all()
    
    return [
        {
            "id": row.id,
            "username": row.username,
            "email": row.email,
            "total_posts": row.total_posts
        }
        for row in result
    ]

@app.get("/posts/most-liked")
async def get_most_liked_posts(
    limit: int = Query(10, ge=1, le=100, description="Número de posts no ranking"),
    db: Session = Depends(get_db)
):
    """Ranking dos posts mais curtidos"""
    result = db.query(
        Post.id,
        Post.title,
        Post.content,
        Post.created_at,
        User.username.label('author_username'),
        func.count(Like.id).label('likes_count')
    ).join(User, Post.user_id == User.id)\
     .join(Like, Post.id == Like.post_id)\
     .group_by(Post.id, Post.title, Post.content, Post.created_at, User.username)\
     .order_by(desc(func.count(Like.id)))\
     .limit(limit)\
     .all()
    
    return [
        {
            "id": row.id,
            "title": row.title,
            "content": row.content[:200] + "..." if len(row.content) > 200 else row.content,
            "created_at": row.created_at,
            "author_username": row.author_username,
            "likes_count": row.likes_count
        }
        for row in result
    ]

@app.get("/analytics/overview")
async def get_analytics_overview(db: Session = Depends(get_db)):
    """Visão geral das estatísticas da plataforma"""
    total_users = db.query(User).count()
    total_posts = db.query(Post).count()
    total_likes = db.query(Like).count()
    
    # Média de posts por usuário
    avg_posts_per_user = total_posts / total_users if total_users > 0 else 0
    
    # Média de likes por post
    avg_likes_per_post = total_likes / total_posts if total_posts > 0 else 0
    
    # Usuário mais ativo
    most_active_user = db.query(
        User.username,
        func.count(Post.id).label('posts_count')
    ).join(Post)\
     .group_by(User.id, User.username)\
     .order_by(desc(func.count(Post.id)))\
     .first()
    
    # Post mais curtido
    most_liked_post = db.query(
        Post.title,
        User.username.label('author'),
        func.count(Like.id).label('likes_count')
    ).join(User, Post.user_id == User.id)\
     .join(Like, Post.id == Like.post_id)\
     .group_by(Post.id, Post.title, User.username)\
     .order_by(desc(func.count(Like.id)))\
     .first()
    
    return {
        "total_users": total_users,
        "total_posts": total_posts,
        "total_likes": total_likes,
        "avg_posts_per_user": round(avg_posts_per_user, 2),
        "avg_likes_per_post": round(avg_likes_per_post, 2),
        "most_active_user": {
            "username": most_active_user.username if most_active_user else None,
            "posts_count": most_active_user.posts_count if most_active_user else 0
        },
        "most_liked_post": {
            "title": most_liked_post.title if most_liked_post else None,
            "author": most_liked_post.author if most_liked_post else None,
            "likes_count": most_liked_post.likes_count if most_liked_post else 0
        }
    }

@app.get("/users/{user_id}/posts/paginated")
async def get_user_posts_paginated(
    user_id: int,
    page: int = Query(1, ge=1, description="Número da página"),
    per_page: int = Query(50, ge=1, le=1000, description="Registros por página"),
    order_by: str = Query("created_at", description="Campo para ordenação"),
    order_dir: str = Query("desc", description="Direção da ordenação"),
    db: Session = Depends(get_db)
):
    """Posts de um usuário específico com paginação"""
    # Verificar se usuário existe
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    offset = (page - 1) * per_page
    
    # Contar total de posts do usuário
    total = db.query(Post).filter(Post.user_id == user_id).count()
    
    # Construir query com ordenação
    query = db.query(Post).filter(Post.user_id == user_id)
    
    if order_by == "likes_count":
        likes_subquery = db.query(
            Like.post_id,
            func.count(Like.id).label('likes_count')
        ).group_by(Like.post_id).subquery()
        
        query = query.outerjoin(likes_subquery, Post.id == likes_subquery.c.post_id)
        if order_dir == "desc":
            query = query.order_by(desc(func.coalesce(likes_subquery.c.likes_count, 0)))
        else:
            query = query.order_by(func.coalesce(likes_subquery.c.likes_count, 0))
    elif order_by == "title":
        if order_dir == "desc":
            query = query.order_by(desc(Post.title))
        else:
            query = query.order_by(Post.title)
    else:  # created_at
        if order_dir == "desc":
            query = query.order_by(desc(Post.created_at))
        else:
            query = query.order_by(Post.created_at)
    
    # Buscar posts da página
    posts = query.offset(offset).limit(per_page).all()
    
    # Adicionar contagem de likes
    for post in posts:
        post.likes_count = len(post.likes)
    
    # Calcular informações de paginação
    pages = (total + per_page - 1) // per_page
    has_next = page < pages
    has_prev = page > 1
    
    return {
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email
        },
        "posts": {
            "items": posts,
            "total": total,
            "page": page,
            "per_page": per_page,
            "pages": pages,
            "has_next": has_next,
            "has_prev": has_prev
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
