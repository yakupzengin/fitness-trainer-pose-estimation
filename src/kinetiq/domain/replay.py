"""Replay timestamped golden traces through v2 trackers."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from kinetiq.catalog.registry import build_registry
from kinetiq.catalog.traces import load_trace
from kinetiq.domain.samples import MovementSample
from kinetiq.domain.tracking import HoldTracker, RepetitionTracker
from kinetiq.domain.tracking.bilateral_tracker import BilateralRepetitionTracker


def _primary_feature_id(exercise_id: str) -> str:
    defn = build_registry().get(exercise_id)
    return next(iter(defn.features.keys()))


def replay_samples(exercise_id: str, samples: list[tuple[int, dict[str, float]]]) -> dict[str, Any]:
    """Replay raw (t_us, features) tuples for an exercise id."""
    registry = build_registry()
    defn = registry.get(exercise_id)
    feature_id = _primary_feature_id(defn.exercise_id)

    if defn.mode == "hold":
        hold_tracker = HoldTracker(defn)
        for t_us, raw in samples:
            mapped = {feature_id: float(raw.get(feature_id, next(iter(raw.values()))))}
            hold_tracker.ingest(MovementSample(t_us=t_us, features=mapped))
        return {
            "exercise_id": defn.exercise_id,
            "completed_holds": hold_tracker.state.completed_holds,
            "hold_ms": hold_tracker.state.hold_ms,
        }

    if defn.side_policy is not None:
        bilateral = BilateralRepetitionTracker(defn)
        for t_us, features in samples:
            bilateral.ingest(MovementSample(t_us=t_us, features=dict(features)))
        return {
            "exercise_id": defn.exercise_id,
            "valid_reps": bilateral.state.valid_reps,
            "left_reps": bilateral.state.left.valid_reps,
            "right_reps": bilateral.state.right.valid_reps,
        }

    repetition = RepetitionTracker(defn)
    for t_us, raw in samples:
        value = float(raw.get(feature_id, raw.get("angle", next(iter(raw.values())))))
        repetition.ingest(MovementSample(t_us=t_us, features={feature_id: value}))
    return {
        "exercise_id": defn.exercise_id,
        "valid_reps": repetition.state.valid_reps,
        "active_phase": repetition.state.active_phase,
    }


def replay_golden(path: Path) -> dict[str, Any]:
    trace = load_trace(path)
    samples = [(int(s["t_us"]), dict(s["features"])) for s in trace["samples"]]
    return replay_samples(trace["exercise_id"], samples)