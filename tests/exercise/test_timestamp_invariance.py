"""E-02: identical timestamped samples → identical rep outcomes."""

from hypothesis import given, settings
from hypothesis import strategies as st

from kinetiq.catalog.registry import build_registry
from kinetiq.domain.samples import MovementSample
from kinetiq.domain.tracking import RepetitionTracker

SQUAT_CYCLE = [175.0, 100.0, 85.0, 85.0, 130.0, 175.0]


def _run_timeline(pairs: list[tuple[int, float]]) -> int:
    squat = build_registry().get("squat")
    tracker = RepetitionTracker(squat)
    for t_us, angle in pairs:
        tracker.ingest(MovementSample(t_us=t_us, features={"knee_flexion": angle}))
    return tracker.state.valid_reps


def test_replay_identical_timeline_produces_same_reps():
    timeline = [
        (0, 175.0),
        (600_000, 100.0),
        (1_200_000, 85.0),
        (1_400_000, 85.0),
        (2_000_000, 130.0),
        (2_600_000, 175.0),
    ]
    assert _run_timeline(timeline) == 1
    assert _run_timeline(list(timeline)) == 1


@given(multiplier=st.integers(min_value=1, max_value=8))
@settings(max_examples=20, deadline=None)
def test_rep_count_invariant_when_gaps_exceed_min_cycle(multiplier: int):
    step = 700_000 * multiplier
    t = 0
    timeline: list[tuple[int, float]] = []
    for angle in SQUAT_CYCLE:
        timeline.append((t, angle))
        t += step
    assert _run_timeline(timeline) == 1
