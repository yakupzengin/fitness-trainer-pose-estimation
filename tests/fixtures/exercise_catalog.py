"""Audit-aligned expectations for all 18 legacy exercise definition files."""

# ruff: noqa: E501

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

ExerciseMode = Literal["repetition", "duration"]
EngineClass = Literal["BaseExercise", "BilateralExercise", "DurationExercise"]


@dataclass(frozen=True, slots=True)
class ExerciseWitness:
    exercise_id: str
    mode: ExerciseMode
    engine_class: EngineClass
    audit_notes: str
    named_case: str


# One named witness per exercise (M0-01 coverage contract).
EXERCISE_WITNESSES: tuple[ExerciseWitness, ...] = (
    ExerciseWitness(
        "bicep_curl",
        "repetition",
        "BilateralExercise",
        "F07 bilateral angle key mismatch",
        "bilateral_yaml_keys",
    ),
    ExerciseWitness("calf_raise", "repetition", "BaseExercise", "standard FSM", "load_and_states"),
    ExerciseWitness(
        "deadlift",
        "repetition",
        "BaseExercise",
        "F07 sparse intermediate return",
        "sparse_return_path",
    ),
    ExerciseWitness(
        "glute_bridge", "repetition", "BaseExercise", "standard FSM", "load_and_states"
    ),
    ExerciseWitness(
        "hammer_curl",
        "repetition",
        "BilateralExercise",
        "reference bilateral config",
        "bilateral_left_right_keys",
    ),
    ExerciseWitness(
        "high_knees",
        "repetition",
        "BilateralExercise",
        "F07 alternating sides",
        "bilateral_alternation",
    ),
    ExerciseWitness(
        "jumping_jack", "repetition", "BaseExercise", "standard FSM", "load_and_states"
    ),
    ExerciseWitness("leg_raise", "repetition", "BaseExercise", "standard FSM", "load_and_states"),
    ExerciseWitness(
        "lateral_raise", "repetition", "BaseExercise", "standard FSM", "load_and_states"
    ),
    ExerciseWitness("lunge", "repetition", "BaseExercise", "standard FSM", "load_and_states"),
    ExerciseWitness(
        "mountain_climber",
        "repetition",
        "BilateralExercise",
        "F07 bilateral without independent proof",
        "bilateral_alternation",
    ),
    ExerciseWitness(
        "plank", "duration", "DurationExercise", "F07 hold timing semantics", "duration_hold_state"
    ),
    ExerciseWitness("push_up", "repetition", "BaseExercise", "priority FSM", "load_and_states"),
    ExerciseWitness(
        "shoulder_press", "repetition", "BaseExercise", "standard FSM", "load_and_states"
    ),
    ExerciseWitness("side_lunge", "repetition", "BaseExercise", "standard FSM", "load_and_states"),
    ExerciseWitness(
        "squat", "repetition", "BaseExercise", "F04 premature ascent count", "squat_ascent_trigger"
    ),
    ExerciseWitness(
        "tricep_dip", "repetition", "BaseExercise", "F07 sparse return", "sparse_return_path"
    ),
    ExerciseWitness(
        "wall_sit", "duration", "DurationExercise", "duration hold", "duration_hold_state"
    ),
)

WITNESS_BY_ID: dict[str, ExerciseWitness] = {w.exercise_id: w for w in EXERCISE_WITNESSES}
