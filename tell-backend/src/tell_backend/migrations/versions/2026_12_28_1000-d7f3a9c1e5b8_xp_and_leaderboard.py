"""xp and leaderboard: words, lessons and exams counted per day, lesson results, leaving the leaderboard

Revision ID: d7f3a9c1e5b8
Revises: c5a8e2b4d6f1
Create Date: 2026-12-28 10:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "d7f3a9c1e5b8"
down_revision: str | Sequence[str] | None = "c5a8e2b4d6f1"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table("daily_activity") as b:
        for name in ("words", "lessons", "exams"):
            b.add_column(sa.Column(name, sa.Integer(), nullable=False, server_default="0"))
    with op.batch_alter_table("app_user") as b:
        b.add_column(sa.Column("leaderboard_hidden", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.create_table(
        "lesson_result",
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("lang", sa.String(length=5), nullable=False),
        sa.Column("lesson_id", sa.Integer(), nullable=False),
        sa.Column("best", sa.Float(), nullable=False),
        sa.Column("passed_at", sa.BigInteger(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["app_user.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id", "lang", "lesson_id"),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("lesson_result")
    with op.batch_alter_table("app_user") as b:
        b.drop_column("leaderboard_hidden")
    with op.batch_alter_table("daily_activity") as b:
        for name in ("exams", "lessons", "words"):
            b.drop_column(name)
