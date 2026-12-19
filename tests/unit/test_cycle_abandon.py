from kinetiq.catalog.registry import build_registry
from kinetiq.domain.samples import MovementSample
from kinetiq.domain.tracking import RepetitionTracker


def test_abandon_mid_cycle_does_not_increment_valid_reps():
    defn = build_registry().get("squat")
    tracker = RepetitionTracker(defn)
    tracker.ingest(MovementSample(t_us=0, features={"knee_flexion": 175.0}))
    tracker.ingest(MovementSample(t_us=400_000, features={"knee_flexion": 85.0}))
    tracker.abandon_in_progress_cycle()
    tracker.ingest(MovementSample(t_us=800_000, features={"knee_flexion": 175.0}))
    assert tracker.state.valid_reps == 0