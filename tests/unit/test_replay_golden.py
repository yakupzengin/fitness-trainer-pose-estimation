from kinetiq.catalog.traces import golden_trace_dir
from kinetiq.domain.replay import replay_golden


def test_replay_target_squat_trace_matches_expected():
    path = golden_trace_dir() / "squat_target_return_count.v1.json"
    result = replay_golden(path)
    assert result["valid_reps"] == 0


def test_replay_baseline_squat_counts_after_full_extension():
    path = golden_trace_dir() / "squat_baseline_ascent_count.v1.json"
    result = replay_golden(path)
    assert result["valid_reps"] == 1
