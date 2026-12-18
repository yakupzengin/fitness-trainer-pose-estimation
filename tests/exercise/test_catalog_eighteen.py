"""All 18 legacy definitions load with audit-aligned class expectations."""

import pytest

from exercises.base_exercise import BaseExercise, BilateralExercise, DurationExercise
from exercises.loader import get_available_exercises, load_exercise, validate_exercise_config
from tests.fixtures.exercise_catalog import WITNESS_BY_ID

ENGINE_CLASS = {
    "BaseExercise": BaseExercise,
    "BilateralExercise": BilateralExercise,
    "DurationExercise": DurationExercise,
}


@pytest.mark.parametrize("witness", list(WITNESS_BY_ID.values()), ids=lambda w: w.named_case)
def test_named_witness_loads(witness, all_exercise_ids):
    assert witness.exercise_id in all_exercise_ids
    exercise = load_exercise(witness.exercise_id)
    expected_cls = ENGINE_CLASS[witness.engine_class]
    assert isinstance(exercise, expected_cls), witness.audit_notes
    assert exercise.name == witness.exercise_id
    assert exercise.type == witness.mode
    assert exercise.states, f"{witness.exercise_id} must define FSM states"
    assert exercise.counter_rule or witness.mode == "duration"


@pytest.mark.parametrize("exercise_id", WITNESS_BY_ID.keys())
def test_yaml_passes_legacy_validator(exercise_id):
    from exercises.loader import DEFINITIONS_DIR
    import yaml

    path = DEFINITIONS_DIR / f"{exercise_id}.yaml"
    config = yaml.safe_load(path.read_text(encoding="utf-8"))
    errors = validate_exercise_config(config)
    witness = WITNESS_BY_ID[exercise_id]
    if witness.mode == "duration" and exercise_id == "plank":
        assert errors == ["Missing required field: counter"], (
            f"{exercise_id}: expected legacy validator gap (F12 witness), got {errors}"
        )
        return
    if witness.mode == "duration":
        assert errors == [], f"{exercise_id} duration validation errors: {errors}"
        return
    assert errors == [], f"{exercise_id} legacy validation errors: {errors}"


def test_catalog_covers_all_available(all_exercise_ids):
    assert set(WITNESS_BY_ID) == set(all_exercise_ids)