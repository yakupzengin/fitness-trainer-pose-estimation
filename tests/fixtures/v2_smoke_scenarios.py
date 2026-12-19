"""Minimal per-exercise replay timelines (E-03 smoke witnesses)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SmokeScenario:
    exercise_id: str
    samples: tuple[tuple[int, dict[str, float]], ...]
    expected_valid_reps: int | None = None
    expected_completed_holds: int | None = None


def _rep_cycle(
    feature: str, start: float, bottom: float, *, min_cycle_ms: int
) -> tuple[tuple[int, dict[str, float]], ...]:
    hold_bottom = max(80_000, min_cycle_ms * 80)
    end = max(min_cycle_ms * 1000 + 400_000, 1_200_000)
    return (
        (0, {feature: start}),
        (300_000, {feature: bottom}),
        (300_000 + hold_bottom, {feature: bottom}),
        (end, {feature: start}),
        (end + 100_000, {feature: start}),
    )


def _bilateral_left_rep(
    *,
    min_cycle_ms: int,
    start: float = 160.0,
    bottom: float = 40.0,
) -> tuple[tuple[int, dict[str, float]], ...]:
    end = max(min_cycle_ms * 1000 + 400_000, 1_200_000)
    return (
        (0, {"left_angle": start, "right_angle": start}),
        (350_000, {"left_angle": bottom, "right_angle": start}),
        (500_000, {"left_angle": bottom, "right_angle": start}),
        (end, {"left_angle": start, "right_angle": start}),
    )


def _hold_cycle(
    feature: str,
    *,
    rest: float,
    hold: float,
    target_ms: int,
) -> tuple[tuple[int, dict[str, float]], ...]:
    enter_us = 400_000
    stable_us = enter_us + 250_000
    end_us = stable_us + target_ms * 1000 + 500_000
    return (
        (0, {feature: rest}),
        (enter_us, {feature: hold}),
        (stable_us, {feature: hold}),
        (end_us, {feature: hold}),
    )


def _lateral_raise_rep() -> tuple[tuple[int, dict[str, float]], ...]:
    return (
        (0, {"shoulder_abduction": 85}),
        (120_000, {"shoulder_abduction": 85}),
        (400_000, {"shoulder_abduction": 20}),
        (520_000, {"shoulder_abduction": 20}),
        (1_400_000, {"shoulder_abduction": 85}),
        (1_520_000, {"shoulder_abduction": 85}),
    )


SMOKE_SCENARIOS: dict[str, SmokeScenario] = {
    "squat": SmokeScenario("squat", _rep_cycle("knee_flexion", 175, 85, min_cycle_ms=600), 1),
    "push_up": SmokeScenario(
        "push_up", _rep_cycle("elbow_flexion", 160, 65, min_cycle_ms=800), 1
    ),
    "jumping_jack": SmokeScenario(
        "jumping_jack", _rep_cycle("arm_spread", 160, 25, min_cycle_ms=300), 1
    ),
    "calf_raise": SmokeScenario(
        "calf_raise", _rep_cycle("ankle_flexion", 170, 150, min_cycle_ms=500), 1
    ),
    "deadlift": SmokeScenario(
        "deadlift", _rep_cycle("hip_hinge", 170, 95, min_cycle_ms=1000), 1
    ),
    "lunge": SmokeScenario(
        "lunge", _rep_cycle("front_knee", 170, 95, min_cycle_ms=1000), 1
    ),
    "side_lunge": SmokeScenario(
        "side_lunge", _rep_cycle("lead_knee", 170, 95, min_cycle_ms=1000), 1
    ),
    "leg_raise": SmokeScenario(
        "leg_raise", _rep_cycle("hip_flexion", 170, 85, min_cycle_ms=800), 1
    ),
    "shoulder_press": SmokeScenario(
        "shoulder_press", _rep_cycle("elbow_flexion", 160, 85, min_cycle_ms=800), 1
    ),
    "glute_bridge": SmokeScenario(
        "glute_bridge", _rep_cycle("hip_extension", 165, 115, min_cycle_ms=800), 1
    ),
    "tricep_dip": SmokeScenario(
        "tricep_dip", _rep_cycle("elbow_flexion", 160, 85, min_cycle_ms=800), 1
    ),
    "lateral_raise": SmokeScenario("lateral_raise", _lateral_raise_rep(), 1),
    "hammer_curl": SmokeScenario(
        "hammer_curl",
        _bilateral_left_rep(min_cycle_ms=500),
        1,
    ),
    "bicep_curl": SmokeScenario(
        "bicep_curl",
        _bilateral_left_rep(min_cycle_ms=500),
        1,
    ),
    "high_knees": SmokeScenario(
        "high_knees",
        _bilateral_left_rep(min_cycle_ms=500, start=160, bottom=80),
        1,
    ),
    "mountain_climber": SmokeScenario(
        "mountain_climber",
        _bilateral_left_rep(min_cycle_ms=500, start=160, bottom=80),
        1,
    ),
    "plank": SmokeScenario(
        "plank",
        _hold_cycle("body_line", rest=120, hold=170, target_ms=30_000),
        expected_completed_holds=1,
    ),
    "wall_sit": SmokeScenario(
        "wall_sit",
        _hold_cycle("knee_flexion", rest=160, hold=90, target_ms=30_000),
        expected_completed_holds=1,
    ),
}