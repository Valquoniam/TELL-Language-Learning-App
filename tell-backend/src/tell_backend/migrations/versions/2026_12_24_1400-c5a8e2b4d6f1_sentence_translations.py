"""sentence translations: example sentences translated into the app's languages, shared by every user

Revision ID: c5a8e2b4d6f1
Revises: b3e7d1f9a2c6
Create Date: 2026-12-24 14:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "c5a8e2b4d6f1"
down_revision: str | Sequence[str] | None = "b3e7d1f9a2c6"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "sentence_translation",
        sa.Column("lang", sa.String(length=5), nullable=False),
        sa.Column("target", sa.String(length=5), nullable=False),
        sa.Column("key", sa.String(length=64), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("translation", sa.Text(), nullable=False),
        sa.Column("created_at", sa.BigInteger(), nullable=False),
        sa.PrimaryKeyConstraint("lang", "target", "key"),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("sentence_translation")
