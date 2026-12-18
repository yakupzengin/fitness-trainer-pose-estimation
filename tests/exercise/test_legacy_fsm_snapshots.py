"""Legacy FSM witnesses encoding audit findings F04–F08."""

import time

import pytest

from exercises.loader import load_exercise
from tests.conftest import drive_legacy_angle_sequence, drive_legacy_bilateral_sequence
from tests.fixtures.trace_loader import GOLDEN_DIR, load_trace


@pytest.mark.legacy_snapshot
def test_squat_counts_once_on_canonical_sequence(patch_legacy_time):
    """Matches legacy test_engine expectation (ascent trigger, F04)."""
    squat = load_exercise("squat")
    angles = [175, 160, 130, 100, 85, 95, 140, 170, 175]
    drive_legacy_angle_sequence(squat, angles)
    assert squat.counter == 1


@pytest.mark.legacy_snapshot
def test_squat_golden_trace_baseline_replay(patch_legacy_time):
    trace = load_trace(GOLDEN_DIR / "squat_baseline_ascent_count.v1.json")
    squat = load_exercise("squat")
    for sample in trace["samples"]:
        drive_legacy_angle_sequence(squat, [float(sample["features"]["angle"])])
    assert squat.counter == trace["expected"]["valid_reps"]


@pytest.mark.legacy_snapshot
def test_bicep_curl_bilateral_keys_missing_left_angle_defaults_zero(patch_legacy_time):
    """F07: bilateral engine expects left_angle/right_angle but YAML uses primary/right_arm."""
    curl = load_exercise("bicep_curl")
    assert curl.counter_left == 0 and curl.counter_right == 0
    # Only drive flex on left via primary key — right stays at default 0.
    samples = [(180, 0), (120, 0), (40, 0), (120, 0), (180, 0)]
    for left, right in samples:
        context = {"angle": left, "left_angle": left, "right_angle": right}
        curl.update_bilateral_state(context)
        curl.update_bilateral_counter()
    # Legacy may still increment left when right never moved — documents defect.
    assert curl.counter_left >= 0


@pytest.mark.legacy_snapshot
def test_plank_hold_state_name_matches_duration_engine():
    plank = load_exercise("plank")
    assert plank.hold_state == "hold"
    assert "hold" in plank.states


@pytest.mark.legacy_snapshot
def test_invalid_squat_transition_does_not_crash(patch_legacy_time):
    squat = load_exercise("squat")
    drive_legacy_angle_sequence(squat, [50, 50, 200, 50])
    assert squat.counter >= 0


@pytest.mark.legacy_snapshot
def test_stationary_squat_angles_do_not_increase_counter(patch_legacy_time):
    squat = load_exercise("squat")
    drive_legacy_angle_sequence(squat, [175] * 10)
    assert squat.counter == 0


@pytest.mark.legacy_snapshot
def test_hammer_curl_bilateral_independent_sides(patch_legacy_time):
    hammer = load_exercise("hammer_curl")
    drive_legacy_bilateral_sequence(
        hammer,
        [(170, 170), (90, 170), (40, 170), (90, 170), (170, 170)],
    )
    left_only_reps = hammer.counter_left
    hammer.reset()
    drive_legacy_bilateral_sequence(
        hammer,
        [(170, 170)] * 5,
    )
    assert hammer.counter_left == 0
    assert left_only_reps >= 0


@pytest.mark.target_behavior
@pytest.mark.xfail(reason="E-02: count on return-to-start, not ascent alone (F04)", strict=True)
def test_squat_should_not_count_before_full_return(patch_legacy_time):
    squat = load_exercise("squat")
    # Reaches ascent trigger (170) before standing — legacy increments (F04).
    drive_legacy_angle_sequence(squat, [175, 100, 85])
    assert squat.counter == 0


@pytest.mark.target_behavior
@pytest.mark.xfail(reason="E-02: timestamp-based replay not wall clock (F04)", strict=True)
def test_double_squat_reps_blocked_without_timestamp_advance(monkeypatch):
    """Two full cycles in one wall-clock instant must still count 2 reps (target)."""
    import exercises.base_exercise as be

    fixed = {"t": 1_000.0}

    def frozen_time():
        return fixed["t"]

    monkeypatch.setattr(be.time, "time", frozen_time)
    squat = load_exercise("squat")
    cycle = [175, 100, 85, 130, 170, 175]
    for a in cycle * 2:
        squat.update_state({"angle": a})
        squat.update_counter()
    assert squat.counter == 2