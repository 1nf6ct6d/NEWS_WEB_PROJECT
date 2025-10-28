"""lab2: roles, password_hash, refresh_sessions

Revision ID: 4072fd96125f
Revises: 0002_seed_mock_data
Create Date: 2025-10-17 15:19:47.664786
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "4072fd96125f"
down_revision = "0002_seed_mock_data"
branch_labels = None
depends_on = None


def upgrade() -> None:
    userrole = sa.Enum("user", "admin", name="userrole")
    userrole.create(op.get_bind(), checkfirst=True)

    op.add_column(
        "users",
        sa.Column("role", userrole, nullable=False, server_default="user"),
    )

    op.alter_column("users", "role", server_default=None)

    op.add_column(
        "users",
        sa.Column("password_hash", sa.String(length=255), nullable=True),
    )

    op.create_table(
        "refresh_sessions",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("user_agent", sa.String(length=512), nullable=True),
        sa.Column("ip", sa.String(length=64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_refresh_sessions_user_id", "refresh_sessions", ["user_id"], unique=False
    )

def downgrade() -> None:
    op.drop_index("ix_refresh_sessions_user_id", table_name="refresh_sessions")
    op.drop_table("refresh_sessions")

    op.drop_column("users", "password_hash")
    op.drop_column("users", "role")


    userrole = sa.Enum("user", "admin", name="userrole")
    userrole.drop(op.get_bind(), checkfirst=True)
