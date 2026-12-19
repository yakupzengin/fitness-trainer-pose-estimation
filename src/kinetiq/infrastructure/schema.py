"""Database schema setup (Alembic-first)."""

from __future__ import annotations

import os
import sqlite3
from pathlib import Path


def _sqlite_has_table(db_path: Path, table_name: str) -> bool:
    if not db_path.is_file():
        return False
    conn = sqlite3.connect(db_path)
    try:
        row = conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name=? LIMIT 1",
            (table_name,),
        ).fetchone()
        return row is not None
    finally:
        conn.close()


def _alembic_revision(db_path: Path) -> str | None:
    if not _sqlite_has_table(db_path, "alembic_version"):
        return None
    conn = sqlite3.connect(db_path)
    try:
        row = conn.execute("SELECT version_num FROM alembic_version LIMIT 1").fetchone()
        return str(row[0]) if row and row[0] else None
    finally:
        conn.close()


def ensure_schema(db_path: Path, repo_root: Path | None = None) -> None:
    """Apply Alembic migrations to the SQLite file at ``db_path``."""
    from alembic import command
    from alembic.config import Config

    url = f"sqlite:///{db_path.as_posix()}"
    os.environ["KINETIQ_DATABASE_URL"] = url
    root = repo_root or Path(__file__).resolve().parents[3]
    cfg = Config(str(root / "alembic.ini"))
    cfg.set_main_option("script_location", str(root / "migrations"))

    has_workouts = _sqlite_has_table(db_path, "workouts")
    revision = _alembic_revision(db_path)
    # Legacy DBs: create_all and/or empty `alembic_version` without a revision row.
    if has_workouts and revision is None:
        command.stamp(cfg, "head")
        return

    command.upgrade(cfg, "head")