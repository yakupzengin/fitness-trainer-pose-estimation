"""Replay generated per-exercise smoke golden JSON fixtures."""

import pytest
from tests.fixtures.trace_loader import iter_golden_traces, load_trace

from kinetiq.domain.replay import replay_golden


def _smoke_paths():
    return [p for p in iter_golden_traces() if p.name.endswith("_smoke.v1.json")]


@pytest.mark.parametrize("path", _smoke_paths())
def test_smoke_golden_file_matches_expected(path):
    trace = load_trace(path)
    result = replay_golden(path)
    expected = trace["expected"]
    if "valid_reps" in expected:
        assert result["valid_reps"] == expected["valid_reps"]
    if "completed_holds" in expected:
        assert result["completed_holds"] == expected["completed_holds"]