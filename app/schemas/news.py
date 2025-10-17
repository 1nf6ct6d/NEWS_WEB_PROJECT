from datetime import datetime
from pydantic import BaseModel, HttpUrl, Field

class NewsBase(BaseModel):
    title: str = Field(..., max_length=255)
    content: dict
    cover_url: HttpUrl | None = None

class NewsCreate(NewsBase):
    author_id: int

class NewsUpdate(BaseModel):
    title: str | None = Field(None, max_length=255)
    content: dict | None = None
    cover_url: HttpUrl | None = None

class NewsOut(NewsBase):
    id: int
    published_at: datetime
    author_id: int

    class Config:
        from_attributes = True
