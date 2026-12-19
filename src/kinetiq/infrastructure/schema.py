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
    has_alembic = _sqlite_has_table(db_path, "alembic_version")
    # Legacy DBs created via SQLAlchemy create_all before Alembic wiring.
    if has_workouts and not has_alembic:
        command.stamp(cfg, "head")
        return

    command.upgrade(cfg, "head")