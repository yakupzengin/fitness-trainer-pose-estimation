import sqlite3
import sys
from pathlib import Path

p = Path(sys.argv[1] if len(sys.argv) > 1 else "src/instance/kinetiq.db")
if not p.is_file():
    print("missing", p)
    raise SystemExit(1)
c = sqlite3.connect(p)
tabs = [r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")]
print("path", p.resolve())
print("tables", tabs)
if "alembic_version" in tabs:
    print("alembic_version", c.execute("SELECT version_num FROM alembic_version").fetchall())
c.close()