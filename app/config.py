from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+psycopg://postgres:postgres@localhost:5432/newsdb"
    APP_ENV: str = "local"

    class Config:
        env_file = ".env"

settings = Settings()
