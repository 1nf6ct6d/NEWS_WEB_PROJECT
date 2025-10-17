from datetime import datetime
from pydantic import BaseModel, EmailStr, HttpUrl, Field

class UserBase(BaseModel):
    name: str = Field(..., max_length=255)
    email: EmailStr
    avatar_url: HttpUrl | None = None
    is_verified_author: bool = False

class UserCreate(UserBase):
    pass

class UserUpdate(BaseModel):
    name: str | None = Field(None, max_length=255)
    avatar_url: HttpUrl | None = None
    is_verified_author: bool | None = None

class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    registered_at: datetime
    is_verified_author: bool
    avatar_url: HttpUrl | None

    class Config:
        from_attributes = True  
