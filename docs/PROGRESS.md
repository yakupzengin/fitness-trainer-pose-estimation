# Implementation progress and handoff

## Current checkpoint

- **Phase 2 in progress** (approved 2026-12-19).
- Branch: `develop` @ baseline `4c1fa7f`.
- Latest: see `git log -1`.
- **M0** VERIFIED · **M1** partial · **M2** in progress (API + Alembic + history + UI shell).

## Task ledger

| Task ID | Status | Notes |
|---|---|---|
| M0-01, M0-02 | VERIFIED | |
| E-01 | VERIFIED | 18 v2 defs, strict validate |
| E-02 | IN_PROGRESS | Trackers + replay; Hypothesis timeline tests |
| E-03 | IN_PROGRESS | 18 smoke replay witnesses; squat golden xfails on legacy |
| V-01 | IN_PROGRESS | `geometry`, `vision.landmarks`, `vision.features` |
| A-01 | IMPLEMENTED | health, catalog, guest cookie |
| A-02 | IN_PROGRESS | sets/rest; finished workout reload from SQLite on GET |
| A-03 | IN_PROGRESS | prefs, favorites, owner data delete, migrations through 0003 |
| U-01 | IN_PROGRESS | App shell nav, theme tokens, EN/TR settings |
| E-04 | IN_PROGRESS | `summarize_session`, finish `score` on API |
| V-02 | IN_PROGRESS | landmarks API, camera permission, synthetic train |
| U-02 | IN_PROGRESS | Home/Library/History/Train journey |
| U-03 | IN_PROGRESS | Profile + Settings + `/api/v1/me` |
| M-01, M-02, O-* | NOT_STARTED | |

## Verification (local)

```text
uv run pytest tests/ -q   → 184 passed, 4 xfailed, 1 deselected
uv run ruff check src tests → pass
uv run mypy src/kinetiq     → pass
```

## Next

1. E-03 golden traces + replay per exercise; flip squat target xfail when ready.
2. A-02 sets/rest, terminal immutability, epoch on pause.
3. Wire app startup to Alembic (reduce reliance on `create_all`).
4. V-02 camera worker scaffold.