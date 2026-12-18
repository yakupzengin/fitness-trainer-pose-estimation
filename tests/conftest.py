"""Shared pytest configuration for baseline and target regression seams."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Callable, Iterator, List

import pytest


@dataclass
class MonotonicClock:
    """Deterministic `time.time()` substitute for legacy engine tests."""

    value: float = 1_000.0
    step: float = 0.6

    def time(self) -> float:
        current = self.value
        self.value += self.step
        return current


@pytest.fixture
def monotonic_clock() -> MonotonicClock:
    return MonotonicClock()


@pytest.fixture
def patch_legacy_time(monkeypatch, monotonic_clock: MonotonicClock) -> MonotonicClock:
    """Patch legacy engine wall-clock usage for reproducible counter tests."""
    import exercises.base_exercise as be

    monkeypatch.setattr(be.time, "time", monotonic_clock.time)
    return monotonic_clock


def drive_legacy_angle_sequence(
    exercise,
    angles: List[float],
    *,
    angle_key: str = "angle",
    extra_context: dict | None = None,
) -> None:
    """Advance legacy FSM using synthetic angle samples (no landmarks, no camera)."""
    for angle in angles:
        context = {angle_key: angle}
        if extra_context:
            context.update(extra_context)
        exercise.update_state(context)
        exercise.update_counter()


def drive_legacy_bilateral_sequence(
    exercise,
    samples: List[tuple[float, float]],
) -> None:
    """Each sample is (left_angle, right_angle)."""
    for left, right in samples:
        context = {"left_angle": left, "right_angle": right, "angle": left}
        exercise.update_bilateral_state(context)
        exercise.update_bilateral_counter()


@pytest.fixture
def legacy_drive() -> Iterator[Callable]:
    yield drive_legacy_angle_sequence


@pytest.fixture(scope="session")
def all_exercise_ids() -> List[str]:
    from exercises.loader import get_available_exercises

    ids = get_available_exercises()
    assert len(ids) == 18, f"Expected 18 legacy definitions, found {len(ids)}: {ids}"
    return ids