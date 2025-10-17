from __future__ import annotations
import os
import sys
from logging.config import fileConfig
from pathlib import Path
from sqlalchemy import engine_from_config, pool
from alembic import context

try:
    from dotenv import load_dotenv 
except Exception:
    load_dotenv = None

BASE_DIR = Path(__file__).resolve().parents[1] 
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

if load_dotenv:
    env_path = BASE_DIR / ".env"
    if env_path.exists():
        load_dotenv(env_path)

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

DATABASE_URL = os.getenv("DATABASE_URL")
if DATABASE_URL:
    config.set_main_option("sqlalchemy.url", DATABASE_URL)

from app.core.db import Base 
from app.models import user, news, comment, refresh_session

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    if not url:
        raise RuntimeError("sqlalchemy.url не задан. Проверь .env → DATABASE_URL или alembic.ini.")

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        compare_type=True,    
        compare_server_default=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    configuration = config.get_section(config.config_ini_section) or {}
    url = configuration.get("sqlalchemy.url")
    if not url:
        raise RuntimeError("sqlalchemy.url не задан. Проверь .env → DATABASE_URL или alembic.ini.")

    connectable = engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
        future=True,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            compare_server_default=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
