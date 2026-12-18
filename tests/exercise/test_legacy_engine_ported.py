"""Port of test_engine.py with strict assertions (no print-only success)."""

from exercises.base_exercise import BilateralExercise, DurationExercise
from exercises.loader import (
    get_available_exercises,
    get_exercise_info,
    load_exercise,
    validate_exercise_config,
)


def test_all_yaml_definitions_instantiate():
    for name in get_available_exercises():
        exercise = load_exercise(name)
        assert exercise.display_name
        assert exercise.angles


def test_exercise_info_metadata():
    squat_info = get_exercise_info("squat")
    assert squat_info.get("name")
    assert squat_info.get("target_muscles")


def test_config_validation_rejects_missing_angles():
    errors = validate_exercise_config({"name": "broken", "states": {}})
    assert errors

    valid = {
        "name": "probe",
        "angles": {"primary": {"points": ["left_shoulder", "left_hip", "left_knee"]}},
        "states": {"start": {"condition": "angle > 160"}, "down": {"condition": "angle < 100"}},
        "counter": {"trigger_state": "down"},
    }
    assert validate_exercise_config(valid) == []


def test_hammer_curl_is_bilateral():
    ex = load_exercise("hammer_curl")
    assert isinstance(ex, BilateralExercise)


def test_plank_is_duration():
    ex = load_exercise("plank")
    assert isinstance(ex, DurationExercise)
    assert ex.target_duration > 0
