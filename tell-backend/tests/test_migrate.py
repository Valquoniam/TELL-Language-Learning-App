"""The migrations at startup: Alembic is only loaded when the database is behind."""

from alembic.script import ScriptDirectory

from tell_backend.db import migrate


def test_the_latest_migration_is_read_from_the_files_as_alembic_reads_it():
    script = ScriptDirectory.from_config(migrate.alembic_config())
    assert migrate.heads() == set(script.get_heads())


def test_an_up_to_date_database_starts_without_migrating(monkeypatch):
    ran = []
    monkeypatch.setattr(migrate, "upgrade", lambda *a, **k: ran.append(1))
    assert migrate.upgrade_if_needed() is False  # the test database is migrated (conftest.py)
    assert ran == []


def test_a_database_behind_is_migrated(monkeypatch):
    ran = []
    monkeypatch.setattr(migrate, "upgrade", lambda *a, **k: ran.append(1))
    monkeypatch.setattr(migrate, "heads", lambda: {"a_newer_one"})
    assert migrate.upgrade_if_needed() is True
    assert ran == [1]
