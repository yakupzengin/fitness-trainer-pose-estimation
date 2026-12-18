"""Golden replay against v2 repetition tracker (E-02)."""

from tests.fixtures.trace_loader import GOLDEN_DIR, load_trace

from kinetiq.catalog.registry import build_registry
from kinetiq.domain.samples import MovementSample
from kinetiq.domain.tracking import RepetitionTracker


def test_v2_squat_target_trace_does_not_count_at_bottom_only():
    trace = load_trace(GOLDEN_DIR / "squat_target_return_count.v1.json")
    squat = build_registry().get("squat")
    tracker = RepetitionTracker(squat)
    for sample in trace["samples"]:
        tracker.ingest(MovementSample(t_us=int(sample["t_us"]), features=dict(sample["features"])))
    assert tracker.state.valid_reps == trace["expected"]["valid_reps"]


def test_v2_squat_full_cycle_counts_once():
    trace = load_trace(GOLDEN_DIR / "squat_baseline_ascent_count.v1.json")
    squat = build_registry().get("squat")
    tracker = RepetitionTracker(squat)
    # Extend trace with standing hold at end for return_complete.
    samples = list(trace["samples"])
    samples.append({"t_us": 1_200_000, "features": {"angle": 175}, "note": "hold"})
    for sample in samples:
        # Map legacy angle key to v2 knee_flexion feature name.
        features = {"knee_flexion": float(sample["features"]["angle"])}
        tracker.ingest(MovementSample(t_us=int(sample["t_us"]), features=features))
    assert tracker.state.valid_reps == 1
