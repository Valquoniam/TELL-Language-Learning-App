"""walkthrough: the version of the first-visit walkthrough each user finished

Revision ID: e2b6c8d4f0a3
Revises: d7f3a9c1e5b8
Create Date: 2026-12-28 16:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "e2b6c8d4f0a3"
down_revision: str | Sequence[str] | None = "d7f3a9c1e5b8"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema. Everyone starts at 0: existing users get the walkthrough once too."""
    with op.batch_alter_table("app_user") as b:
        b.add_column(sa.Column("walkthrough", sa.Integer(), nullable=False, server_default="0"))


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("app_user") as b:
        b.drop_column("walkthrough")
