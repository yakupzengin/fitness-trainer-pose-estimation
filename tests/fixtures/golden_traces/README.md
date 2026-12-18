# Golden traces

JSON traces follow `GOLDEN_TRACE_SCHEMA.md`. Filenames use `<exercise>_<scenario>.v1.json`.

- `squat_baseline_ascent_count.v1.json` — documents **legacy** expected outcome (used by `legacy_snapshot` replay helper).
- `squat_target_return_count.v1.json` — documents **target** outcome (used by `target_behavior` tests; xfails until E-02).