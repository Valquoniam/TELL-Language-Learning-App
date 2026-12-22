"""word updated_at

Revision ID: 582b9ec10ed3
Revises: 2cf1a03b6f5c
Create Date: 2026-12-22 14:40:36.275778

"""

from collections.abc import Sequence

import sqlalchemy as sa
import sqlmodel  # noqa: F401  (column types used by autogenerate)
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "582b9ec10ed3"
down_revision: str | Sequence[str] | None = "2cf1a03b6f5c"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    # Existing entries count as last changed when they were created
    op.add_column("word", sa.Column("updated_at", sa.BigInteger(), nullable=False, server_default="0"))
    op.execute("UPDATE word SET updated_at = created_at")
    op.create_index(op.f("ix_word_updated_at"), "word", ["updated_at"], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f("ix_word_updated_at"), table_name="word")
    op.drop_column("word", "updated_at")
