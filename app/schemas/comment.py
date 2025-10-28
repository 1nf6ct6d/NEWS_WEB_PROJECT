from datetime import datetime
from pydantic import BaseModel, Field

class CommentBase(BaseModel):
    text: str = Field(..., max_length=2000)

class CommentCreate(CommentBase):
    news_id: int
    author_id: int

class CommentUpdate(BaseModel):
    text: str | None = Field(None, max_length=2000)

class CommentOut(CommentBase):
    id: int
    published_at: datetime
    news_id: int
    author_id: int

    class Config:
        from_attributes = True
