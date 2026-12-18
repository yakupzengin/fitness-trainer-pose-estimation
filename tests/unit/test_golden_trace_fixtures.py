"""Golden trace schema validation (no engine, no camera)."""

from tests.fixtures.trace_loader import iter_golden_traces, load_trace


def test_all_golden_trace_files_validate():
    paths = iter_golden_traces()
    assert paths, "expected at least one golden trace fixture"
    for path in paths:
        trace = load_trace(path)
        assert trace["exercise_id"]
        assert trace["samples"][0]["t_us"] >= 0
