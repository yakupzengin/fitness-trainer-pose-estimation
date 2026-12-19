"""Repetition policy uses sample timestamps for min_cycle_ms."""

from kinetiq.catalog.registry import build_registry
from kinetiq.domain.samples import MovementSample
from kinetiq.domain.tracking import RepetitionTracker


def _squat_cycle(tracker: RepetitionTracker, samples: list[tuple[int, float]]) -> None:
    for t_us, angle in samples:
        tracker.ingest(MovementSample(t_us=t_us, features={"knee_flexion": angle}))


def test_squat_fast_cycle_blocked_by_min_cycle_ms():
    squat = build_registry().get("squat")
    assert squat.repetition is not None
    squat = squat.model_copy(
        update={
            "repetition": squat.repetition.model_copy(update={"min_cycle_ms": 2000}),
        }
    )
    tracker = RepetitionTracker(squat)
    _squat_cycle(
        tracker,
        [(0, 175), (100_000, 100), (200_000, 85), (300_000, 130), (400_000, 175)],
    )
    assert tracker.state.valid_reps == 0


def test_squat_slow_cycle_counts():
    squat = build_registry().get("squat")
    tracker = RepetitionTracker(squat)
    _squat_cycle(
        tracker,
        [
            (0, 175),
            (500_000, 100),
            (1_000_000, 85),
            (1_200_000, 85),
            (1_700_000, 130),
            (2_200_000, 175),
        ],
    )
    assert tracker.state.valid_reps == 1
