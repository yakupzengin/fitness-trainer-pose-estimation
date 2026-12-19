"""Hold tracker timestamp tests."""

from kinetiq.catalog.registry import build_registry
from kinetiq.domain.samples import MovementSample
from kinetiq.domain.tracking import HoldTracker


def test_plank_hold_accumulates_with_timestamps():
    plank = build_registry().get("plank")
    tracker = HoldTracker(plank)
    target_ms = plank.hold.target_ms
    target_us = target_ms * 1000

    # Stable plank line angle
    features = {"body_line": 170.0}
    t = 0
    step = 500_000  # 500ms
    # Allow hold phase min_stable_ms to elapse before crediting time.
    while t <= target_us * 2 + step * 2:
        tracker.ingest(MovementSample(t_us=t, features=features))
        t += step

    assert tracker.state.completed_holds >= 2
    assert tracker.state.hold_ms < target_ms


def test_wall_sit_does_not_accumulate_when_not_in_hold_phase():
    wall = build_registry().get("wall_sit")
    tracker = HoldTracker(wall)
    tracker.ingest(MovementSample(t_us=0, features={"knee_flexion": 160.0}))
    tracker.ingest(MovementSample(t_us=5_000_000, features={"knee_flexion": 160.0}))
    assert tracker.state.completed_holds == 0
