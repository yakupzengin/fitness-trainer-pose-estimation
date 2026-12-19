"""Database schema setup (Alembic-first)."""

from __future__ import annotations

import os
from pathlib import Path


def ensure_schema(db_path: Path, repo_root: Path | None = None) -> None:
    """Apply Alembic migrations to the SQLite file at ``db_path``."""
    from alembic import command
    from alembic.config import Config

    url = f"sqlite:///{db_path.as_posix()}"
    os.environ["KINETIQ_DATABASE_URL"] = url
    root = repo_root or Path(__file__).resolve().parents[3]
    cfg = Config(str(root / "alembic.ini"))
    cfg.set_main_option("script_location", str(root / "migrations"))
    command.upgrade(cfg, "head")