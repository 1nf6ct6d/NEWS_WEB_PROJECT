from __future__ import annotations

import os
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base, Session

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, AliasChoices

class Settings(BaseSettings):
    database_url: str = Field(
        default="postgresql+psycopg://postgres:postgres@localhost:5432/newsdb",
        validation_alias=AliasChoices("DATABASE_URL", "database_url"),
    )

    jwt_secret: str = Field(
        default="change_me_super_secret_key",
        validation_alias=AliasChoices("JWT_SECRET", "jwt_secret"),
    )
    jwt_alg: str = Field(
        default="HS256",
        validation_alias=AliasChoices("JWT_ALG", "jwt_alg"),
    )
    access_ttl_min: int = Field(
        default=15,
        validation_alias=AliasChoices("ACCESS_TTL_MIN", "access_ttl_min"),
    )
    refresh_ttl_days: int = Field(
        default=14,
        validation_alias=AliasChoices("REFRESH_TTL_DAYS", "refresh_ttl_days"),
    )

    github_client_id: str | None = Field(
        default=None,
        validation_alias=AliasChoices("GITHUB_CLIENT_ID", "github_client_id"),
    )
    github_client_secret: str | None = Field(
        default=None,
        validation_alias=AliasChoices("GITHUB_CLIENT_SECRET", "github_client_secret"),
    )
    github_redirect_url: str | None = Field(
        default=None,
        validation_alias=AliasChoices("GITHUB_REDIRECT_URL", "github_redirect_url"),
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore", 
    )
    
    redis_url: str = Field(
        default="redis://localhost:6379/0",
        validation_alias=AliasChoices("REDIS_URL", "redis_url"),
    )
    news_ttl_seconds: int = Field(
        default=300,
        validation_alias=AliasChoices("NEWS_TTL_SECONDS", "news_ttl_seconds"),
    )
    user_ttl_seconds: int = Field(
        default=900,
        validation_alias=AliasChoices("USER_TTL_SECONDS", "user_ttl_seconds"),
    )


settings = Settings()

engine = create_engine(settings.database_url, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
Base = declarative_base()


def get_session() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
