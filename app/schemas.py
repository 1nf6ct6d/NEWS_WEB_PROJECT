from __future__ import annotations
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Any

# User
class UserBase(BaseModel):
    name: str
    email: EmailStr
    is_verified_author: bool = False
    avatar_url: Optional[str] = None

class UserCreate(UserBase):
    pass

class UserUpdate(BaseModel):
    name: Optional[str] = None
    is_verified_author: Optional[bool] = None
    avatar_url: Optional[str] = None

class UserOut(UserBase):
    id: int
    registered_at: datetime

    class Config:
        from_attributes = True

# News
class NewsBase(BaseModel):
    title: str
    content: dict = Field(default_factory=dict)
    cover_url: Optional[str] = None

class NewsCreate(NewsBase):
    author_id: int

class NewsUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[dict] = None
    cover_url: Optional[str] = None

class NewsOut(NewsBase):
    id: int
    published_at: datetime
    author_id: int

    class Config:
        from_attributes = True

# Comment
class CommentBase(BaseModel):
    text: str

class CommentCreate(CommentBase):
    news_id: int
    author_id: int

class CommentUpdate(BaseModel):
    text: Optional[str] = None

class CommentOut(CommentBase):
    id: int
    published_at: datetime
    news_id: int
    author_id: int

    class Config:
        from_attributes = True
