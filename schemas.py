from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

# Schemas para User
class UserBase(BaseModel):
    username: str
    email: str

class UserCreate(UserBase):
    pass

class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[str] = None

class UserResponse(UserBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Schemas para Post (definidos antes para evitar referência circular)
class PostBase(BaseModel):
    title: str
    content: str

class PostCreate(PostBase):
    pass

class PostUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None

# Versão simples do PostResponse sem author para evitar referência circular  
class PostSimple(PostBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime
    likes_count: Optional[int] = 0

    class Config:
        from_attributes = True

# Schema com relacionamentos para User
class UserWithRelationships(UserResponse):
    total_posts: int
    total_likes_received: int
    total_likes_given: int
    posts: List[PostSimple] = []
    likes_given: List['LikeResponse'] = []

    class Config:
        from_attributes = True

class PostResponse(PostBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime
    likes_count: Optional[int] = 0

    class Config:
        from_attributes = True

# Schemas para Like
class LikeBase(BaseModel):
    post_id: int

class LikeCreate(LikeBase):
    pass

class LikeResponse(BaseModel):
    id: int
    user_id: int
    post_id: int
    created_at: datetime
    user: UserResponse
    
    class Config:
        from_attributes = True

# Schemas com relacionamentos completos
class UserWithPosts(UserResponse):
    posts: List[PostResponse] = []

class PostWithLikes(PostResponse):
    likes: List[LikeResponse] = []

# Schema completo do usuário com posts e likes
class UserWithPostsAndLikes(UserResponse):
    total_posts: int
    total_likes_received: int
    total_likes_given: int
    posts: List[PostResponse] = []
    likes_given: List[LikeResponse] = []
    
    class Config:
        from_attributes = True

# Novos schemas para estatísticas detalhadas
class UserDetailedStats(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime
    updated_at: datetime
    total_posts: int
    total_likes_received: int
    total_likes_given: int
    posts_with_likes: List[PostResponse] = []
    recent_likes_given: List[LikeResponse] = []
    
    class Config:
        from_attributes = True

# Resolver referências forward para evitar problemas de importação
UserWithRelationships.model_rebuild()
UserWithPostsAndLikes.model_rebuild()
UserDetailedStats.model_rebuild()
