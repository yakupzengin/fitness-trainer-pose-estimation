# Implementation progress and handoff

## Current checkpoint

- **Phase 2 in progress** (approved 2026-12-19).
- Branch: `develop`.
- Baseline commit: `4c1fa7f717bc5e0acf242274ad888a41e4c882d5`.
- Latest implementation commit: `2207834` (ongoing E/A work).
- Active milestone: **1 · Domain and computer vision** (M0 complete locally).
- Active task: **E-01** (`IN_PROGRESS`) / **E-02** (`IN_PROGRESS` foundation).
- Next: complete E-01 strict catalog + migrate definitions (E-03), continue E-02 tracker hardening.

## Task ledger

| Task ID | Status | Notes |
|---|---|---|
| M0-01 | VERIFIED | pytest harness, 18 witnesses, golden traces, legacy/target xfails |
| M0-02 | VERIFIED | uv lock, `src/kinetiq`, probes, CI skeleton, PyAV PTS smoke |
| E-01 | IN_PROGRESS | v2 schema, validator, squat example; 17 defs pending |
| E-02 | IN_PROGRESS | `RepetitionTracker` + squat replay tests |
| E-03 | NOT_STARTED | |
| E-04 | NOT_STARTED | |
| V-01 | NOT_STARTED | |
| A-01 | IN_PROGRESS | `create_app`, `/healthz`, `/readyz`, `GET /api/v1/exercises` |
| A-02 | NOT_STARTED | |
| A-03 | NOT_STARTED | |
| V-02 | NOT_STARTED | |
| M-01 | NOT_STARTED | |
| M-02 | NOT_STARTED | |
| U-01 | NOT_STARTED | |
| U-02 | NOT_STARTED | |
| U-03 | NOT_STARTED | |
| U-04 | NOT_STARTED | |
| O-01 | NOT_STARTED | |
| O-02 | NOT_STARTED | |
| O-03 | NOT_STARTED | |

## Acceptance gates

| Gate | Status |
|---|---|
| AC-01 | PARTIAL — local uv/pytest/ruff/mypy pass; remote GHA not run |
| AC-02 … AC-18 | NOT_STARTED |

## Commands executed (checkpoint)

```text
uv sync --group dev
uv run pytest tests/ -q          → 61 passed, 4 xfailed, 1 skipped (deselected harness)
uv run ruff check src tests       → pass
uv run ruff format --check src tests → pass (after format)
uv run mypy src/kinetiq           → pass
uv run coach probe                → mediapipe tasks ok (1.5.0)
KINETIQ_PYTEST_FAIL_SMOKE=1 uv run pytest tests/_self_check/… → intentional fail (harness ok)
```

## Blockers

| Item | Impact | Mitigation |
|---|---|---|
| Remote GitHub Actions | Cannot claim CI green | Workflow committed; run when push allowed |
| Full overnight roadmap | Very large scope | Continue dependency order; record in this file |

## Modified modules (recent)

- `tests/**`, `pyproject.toml`, `uv.lock`, `src/kinetiq/**`, `.github/workflows/ci.yml`, `docs/DEV.md`, `frontend/package.json`