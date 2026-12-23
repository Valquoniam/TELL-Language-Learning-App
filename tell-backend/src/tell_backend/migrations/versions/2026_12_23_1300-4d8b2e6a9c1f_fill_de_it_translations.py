"""fill de it translations

Words added to a deck before the `de` and `it` columns existed (bff72e4448a9) kept them empty, so a learner with
an Italian or German interface saw the English meaning. Fill them from the starter lists, and touch `updated_at`
so the apps download the change.

Revision ID: 4d8b2e6a9c1f
Revises: 7c3e9a1f5b2d
Create Date: 2026-12-23 13:00:00.000000

"""

import time
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

from tell_backend.data.languages import LANGS
from tell_backend.data.seed import starters

# revision identifiers, used by Alembic.
revision: str = "4d8b2e6a9c1f"
down_revision: str | Sequence[str] | None = "7c3e9a1f5b2d"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Fill the German and Italian meanings left empty, where a starter gives one."""
    conn = op.get_bind()
    now = int(time.time() * 1000)
    for col in ("de", "it"):
        fill = sa.text(
            f"UPDATE word SET {col} = :value, updated_at = :now WHERE lang = :lang AND word = :word AND {col} = ''"
        )
        for lang in LANGS:
            rows = [
                {"value": e[col], "now": now, "lang": lang, "word": e["word"]} for e in starters(lang) if e.get(col)
            ]
            if rows:
                conn.execute(fill, rows)


def downgrade() -> None:
    """Nothing to undo: the meanings filled in are right either way."""
