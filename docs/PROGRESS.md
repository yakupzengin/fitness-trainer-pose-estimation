# Implementation progress and handoff

## Current checkpoint

- **Phase 2 in progress** (approved 2026-12-19).
- Branch: `develop`.
- Baseline: `4c1fa7f717bc5e0acf242274ad888a41e4c882d5`.
- Latest commit: _(see `git log -1`)_.
- **M0** VERIFIED · **E-01/E-02/E-03** advanced · **A-01** partial.

## Task ledger

| Task ID | Status | Notes |
|---|---|---|
| M0-01 | VERIFIED | Regression harness, 18 legacy witnesses |
| M0-02 | VERIFIED | uv, probes, CI skeleton |
| E-01 | IMPLEMENTED | v2 schema, validator, predicates, `coach validate-exercises --strict` (v2) |
| E-02 | IN_PROGRESS | Repetition/Hold/Bilateral trackers, min_cycle_ms, replay |
| E-03 | IN_PROGRESS | 18/18 v2 YAML in registry; per-exercise golden replay thin |
| E-04 | NOT_STARTED | |
| V-01 | NOT_STARTED | |
| A-01 | IN_PROGRESS | Factory, health, catalog list/detail |
| A-02 | NOT_STARTED | |
| A-03 | NOT_STARTED | |
| V-02 | NOT_STARTED | |
| M-01 | NOT_STARTED | |
| M-02 | NOT_STARTED | |
| U-01–U-04 | NOT_STARTED | |
| O-01–O-03 | NOT_STARTED | |

## Acceptance gates

| Gate | Status |
|---|---|
| AC-01 | PARTIAL — local uv/pytest/ruff/mypy; 99 tests pass (+4 xfail legacy) |
| AC-02 | PARTIAL — 18 v2 defs load; strict validator green on public set |
| AC-03+ | NOT_STARTED |

## Latest verification (local)

```text
uv run pytest tests/ -q     → 99 passed, 4 xfailed, 1 deselected
uv run ruff check src tests → pass
uv run mypy src/kinetiq      → pass
uv run coach validate-exercises --strict → v2_invalid: 0
uv run coach probe             → tasks API ok
```

## Next concrete actions

1. E-02: property tests (timestamp speed invariance), hold completion edge cases.
2. E-03: per-exercise golden traces + replay for all 18.
3. V-01: domain geometry from landmarks (no eval).
4. A-02: workout session API + isolated registry.
5. Frontend vertical slice (U/V milestones).

## Blockers

- Remote GHA not run (no push authorized).
- Legacy `squat_target` xfail remains until legacy engine retired (v2 replay passes).