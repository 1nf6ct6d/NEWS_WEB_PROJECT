from alembic import op
import sqlalchemy as sa
from sqlalchemy.sql import table, column
from sqlalchemy import Integer, String, Boolean, DateTime, Text
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime

# revision identifiers, used by Alembic.
revision = '0002_seed_mock_data'
down_revision = '0001_create_core_tables'
branch_labels = None
depends_on = None

def upgrade():
    users = table('users',
        column('id', Integer),
        column('name', String),
        column('email', String),
        column('registered_at', DateTime),
        column('is_verified_author', Boolean),
        column('avatar_url', String),
    )
    news = table('news',
        column('id', Integer),
        column('title', String),
        column('content', JSONB),
        column('published_at', DateTime),
        column('author_id', Integer),
        column('cover_url', String),
    )
    comments = table('comments',
        column('id', Integer),
        column('text', Text),
        column('published_at', DateTime),
        column('news_id', Integer),
        column('author_id', Integer),
    )

    op.bulk_insert(users, [
        {"id": 1, "name": "Zhenya", "email": "zhenya54@example.com", "registered_at": datetime.utcnow(), "is_verified_author": True, "avatar_url": None},
        {"id": 2, "name": "Alexei", "email": "alexei69@example.com", "registered_at": datetime.utcnow(), "is_verified_author": False, "avatar_url": None},
    ])

    op.bulk_insert(news, [
        {"id": 1, "title": "Hello World", "content": {"body": "First post as JSON"}, "published_at": datetime.utcnow(), "author_id": 1, "cover_url": None},
    ])

    op.bulk_insert(comments, [
        {"id": 1, "text": "Nice post!", "published_at": datetime.utcnow(), "news_id": 1, "author_id": 2},
    ])

def downgrade():
    conn = op.get_bind()
    conn.execute(sa.text("DELETE FROM comments"))
    conn.execute(sa.text("DELETE FROM news"))
    conn.execute(sa.text("DELETE FROM users"))
