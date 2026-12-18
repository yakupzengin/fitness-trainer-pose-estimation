# Golden movement trace format (non-circular)

Version **1** records **timestamped domain inputs** and **expected outcomes** without importing the production engine implementation into the fixture validator. Traces are replayed by future `coach replay` (E-02+) and by pytest witnesses in `tests/fixtures/golden_traces/`.

## JSON object

| Field | Type | Required | Description |
|---|---|---|---|
| `schema_version` | integer | yes | Currently `1`. |
| `exercise_id` | string | yes | Stable catalog id (e.g. `squat`). |
| `description` | string | no | Human-readable scenario name. |
| `audit_finding` | string | no | e.g. `F04` when documenting a baseline defect target. |
| `samples` | array | yes | Ordered timestamped inputs. |
| `expected` | object | yes | Outcomes after full replay. |

### `samples[]` entry

| Field | Type | Required | Description |
|---|---|---|---|
| `t_us` | integer | yes | Monotonic timestamp in microseconds (not wall clock). |
| `features` | object | yes | Numeric features (angles, flags). Keys are exercise-specific. |
| `note` | string | no | Phase label for debugging. |

### `expected` object

| Field | Type | Description |
|---|---|---|
| `valid_reps` | integer | Count of accepted full repetitions. |
| `invalid_reps` | integer | Rejected partial cycles (target engine). |
| `terminal_state` | string | FSM state id at end of stream (legacy or v2). |
| `events` | array | Optional ordered event ids for strict replay diff. |

## Example

See `golden_traces/squat_baseline_ascent_count.v1.json`.

## Validation rules (M0-01)

- `schema_version` must be supported.
- `samples` must be strictly increasing in `t_us`.
- Fixtures must not embed Python code or `eval` expressions.
- Engine unit tests load traces via `tests/unit/test_golden_trace_fixtures.py` only.