from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect


def test_alembic_upgrade_creates_workouts_table(tmp_path: Path, monkeypatch) -> None:
    db_file = tmp_path / "migrate.db"
    url = f"sqlite:///{db_file.as_posix()}"
    monkeypatch.setenv("KINETIQ_DATABASE_URL", url)

    root = Path(__file__).resolve().parents[2]
    cfg = Config(str(root / "alembic.ini"))
    cfg.set_main_option("script_location", str(root / "migrations"))

    command.upgrade(cfg, "head")

    engine = create_engine(url)
    tables = set(inspect(engine).get_table_names())
    assert "workouts" in tables
    assert "alembic_version" in tables
    engine.dispose()
