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

# Schemas para Post
class PostBase(BaseModel):
    title: str
    content: str

class PostCreate(PostBase):
    pass

class PostUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None

class PostResponse(PostBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime
    author: UserResponse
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
