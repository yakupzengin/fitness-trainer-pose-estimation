"""V2 engine honors squat_target_return_count expected outcome."""

from tests.fixtures.trace_loader import GOLDEN_DIR, load_trace

from kinetiq.catalog.registry import build_registry
from kinetiq.domain.samples import MovementSample
from kinetiq.domain.tracking import RepetitionTracker


def test_v2_target_trace_no_rep_at_bottom_only():
    trace = load_trace(GOLDEN_DIR / "squat_target_return_count.v1.json")
    squat = build_registry().get("squat")
    tracker = RepetitionTracker(squat)
    for sample in trace["samples"]:
        angle = float(sample["features"]["angle"])
        tracker.ingest(
            MovementSample(t_us=int(sample["t_us"]), features={"knee_flexion": angle}),
        )
    assert tracker.state.valid_reps == trace["expected"]["valid_reps"]