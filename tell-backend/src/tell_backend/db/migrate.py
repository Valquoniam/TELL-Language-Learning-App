"""Run Alembic migrations from Python (used at startup and by the tests)."""

import re
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from alembic.config import Config

MIGRATIONS = Path(__file__).resolve().parent.parent / "migrations"


def alembic_config(database_url: str | None = None) -> "Config":
    from alembic.config import Config

    cfg = Config()
    cfg.set_main_option("script_location", str(MIGRATIONS))
    if database_url:
        cfg.set_main_option("sqlalchemy.url", database_url)
    return cfg


def upgrade(database_url: str | None = None) -> None:
    """Bring the database schema up to date."""
    from alembic import command

    command.upgrade(alembic_config(database_url), "head")


def heads() -> set[str]:
    """The latest revisions, read from the migration files themselves (without loading Alembic)."""
    revisions: set[str] = set()
    parents: set[str] = set()
    for f in (MIGRATIONS / "versions").glob("*.py"):
        text = f.read_text(encoding="utf-8")
        rev = re.search(r'^revision[^=]*=\s*"(\w+)"', text, re.MULTILINE)
        down = re.search(r"^down_revision[^=]*=(.*)$", text, re.MULTILINE)
        if rev:
            revisions.add(rev[1])
        if down:
            parents.update(re.findall(r'"(\w+)"', down[1]))
    return revisions - parents


def upgrade_if_needed() -> bool:
    """At startup: run the migrations only if the database isn't at the latest one already, so a server that starts
    often (a host that scales to zero) doesn't load Alembic each time. Uses the app's own connection pool, which
    then keeps the connection open for the first request. True if migrations ran."""
    from sqlalchemy import text
    from sqlalchemy.exc import SQLAlchemyError

    from .session import engine

    try:
        with engine.connect() as c:
            current = {r[0] for r in c.execute(text("SELECT version_num FROM alembic_version"))}
    except SQLAlchemyError:  # no table yet (a new database): Alembic creates everything
        current = set()
    if current and current == heads():
        return False
    upgrade()
    return True
