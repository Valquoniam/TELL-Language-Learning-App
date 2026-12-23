"""song translations: the lyrics translated line by line, by page language

Revision ID: 9a5f3c7e1b4d
Revises: 4d8b2e6a9c1f
Create Date: 2026-12-23 15:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "9a5f3c7e1b4d"
down_revision: str | Sequence[str] | None = "4d8b2e6a9c1f"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column("song", sa.Column("translations", sa.JSON(), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("song", "translations")
