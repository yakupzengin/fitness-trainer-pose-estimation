from pathlib import Path

from sqlalchemy import create_engine, text

from kinetiq.infrastructure.db import Base
from kinetiq.infrastructure.schema import ensure_schema


def test_ensure_schema_stamps_legacy_create_all_db(tmp_path: Path):
    db_path = tmp_path / "legacy.db"
    engine = create_engine(f"sqlite:///{db_path.as_posix()}")
    Base.metadata.create_all(engine)
    engine.dispose()
    assert not _table_exists(db_path, "alembic_version")

    ensure_schema(db_path)

    assert _table_exists(db_path, "alembic_version")
    with sqlite_engine(db_path).connect() as conn:
        rev = conn.execute(text("SELECT version_num FROM alembic_version")).scalar()
    assert rev == "20251219_0001"


def _table_exists(db_path: Path, name: str) -> bool:
    import sqlite3

    conn = sqlite3.connect(db_path)
    try:
        row = conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
            (name,),
        ).fetchone()
        return row is not None
    finally:
        conn.close()


def sqlite_engine(db_path: Path):
    return create_engine(f"sqlite:///{db_path.as_posix()}")