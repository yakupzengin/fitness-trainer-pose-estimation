"""Target movement policy regressions (xfail until E-02 VERIFIED)."""

import json
from pathlib import Path

import pytest

from exercises.loader import load_exercise
from tests.conftest import drive_legacy_angle_sequence
from tests.fixtures.trace_loader import GOLDEN_DIR, load_trace


@pytest.mark.target_behavior
@pytest.mark.xfail(reason="E-02: replay squat_target_return_count golden trace", strict=True)
def test_squat_target_golden_trace(patch_legacy_time):
    trace = load_trace(GOLDEN_DIR / "squat_target_return_count.v1.json")
    squat = load_exercise("squat")
    for sample in trace["samples"]:
        angle = float(sample["features"]["angle"])
        drive_legacy_angle_sequence(squat, [angle])
    assert squat.counter == trace["expected"]["valid_reps"]
    assert squat.current_state == trace["expected"]["terminal_state"]


@pytest.mark.target_behavior
@pytest.mark.xfail(reason="E-01: remove eval-based state conditions (F09)", strict=True)
def test_exercise_definitions_have_no_evaluable_condition_strings():
    from exercises.loader import DEFINITIONS_DIR
    import yaml

    for path in DEFINITIONS_DIR.glob("*.yaml"):
        config = yaml.safe_load(path.read_text(encoding="utf-8"))
        for state_name, state_def in (config.get("states") or {}).items():
            condition = state_def.get("condition", "")
            assert not condition, f"{path.stem} state {state_name} still uses legacy condition string"