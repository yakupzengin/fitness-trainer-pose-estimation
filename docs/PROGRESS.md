# Implementation progress and handoff

## Current checkpoint

- **Phase 2 in progress** (approved 2026-12-19).
- Branch: `develop` @ baseline `4c1fa7f`.
- Latest: see `git log -1`.
- **M0** VERIFIED · **M1** partial · **M2** started.

## Task ledger

| Task ID | Status | Notes |
|---|---|---|
| M0-01, M0-02 | VERIFIED | |
| E-01 | VERIFIED | 18 v2 defs, strict validate |
| E-02 | IN_PROGRESS | Trackers + replay; Hypothesis timeline tests |
| E-03 | IN_PROGRESS | 18 defs; squat replay golden |
| E-04 | NOT_STARTED | |
| V-01 | IN_PROGRESS | `geometry`, `vision.landmarks` |
| A-01 | IMPLEMENTED | health, catalog, guest cookie |
| A-02 | IN_PROGRESS | create/start/pause/resume/finish/samples API + runtime |
| A-03 | IN_PROGRESS | SQLAlchemy `WorkoutRecord` smoke |
| V-02, M-01, M-02, U-*, O-* | NOT_STARTED | |

## Verification (local)

```text
uv run pytest tests/ -q   → 110 passed, 4 xfailed, 1 deselected
uv run ruff check src tests → pass
uv run mypy src/kinetiq     → pass
```

## Next

1. Wire A-03 finish → SQLite persist; Alembic initial migration.
2. E-03 per-exercise smoke replay parametrize 18.
3. `coach serve` entrypoint for v2 app.
4. Frontend shell (U-01).