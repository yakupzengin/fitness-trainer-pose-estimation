"""Bilateral independent counting."""

from kinetiq.catalog.registry import build_registry
from kinetiq.domain.samples import MovementSample
from kinetiq.domain.tracking.bilateral_tracker import BilateralRepetitionTracker


def _curl_cycle(tracker: BilateralRepetitionTracker, left: float, right: float, t_us: int):
    tracker.ingest(
        MovementSample(t_us=t_us, features={"left_angle": left, "right_angle": right}),
    )


def test_hammer_curl_left_only_counts_left_side():
    hammer = build_registry().get("hammer_curl")
    tracker = BilateralRepetitionTracker(hammer)
    seq = [
        (170, 170, 0),
        (40, 170, 500_000),
        (170, 170, 1_000_000),
        (40, 170, 1_500_000),
        (170, 170, 2_000_000),
    ]
    for left, right, t in seq:
        _curl_cycle(tracker, left, right, t)
    assert tracker.state.left.valid_reps == 1
    assert tracker.state.right.valid_reps == 0
