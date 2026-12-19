"""E-03 gate: all 18 legacy exercise ids exist in v2 registry."""

import pytest
from tests.fixtures.exercise_catalog import WITNESS_BY_ID

from kinetiq.catalog.registry import build_registry


@pytest.fixture(scope="module")
def registry():
    return build_registry()


def test_registry_has_eighteen_definitions(registry):
    assert len(registry.ids()) == 18


@pytest.mark.parametrize("exercise_id", sorted(WITNESS_BY_ID.keys()))
def test_each_legacy_id_has_v2_definition(registry, exercise_id):
    assert exercise_id in registry.definitions
    defn = registry.get(exercise_id)
    assert defn.exercise_id == exercise_id
    assert defn.display_name
    assert defn.features


@pytest.mark.parametrize("exercise_id", ["plank", "wall_sit"])
def test_hold_exercises_have_hold_policy(registry, exercise_id):
    defn = registry.get(exercise_id)
    assert defn.mode == "hold"
    assert defn.hold is not None
    assert defn.hold.target_ms > 0


@pytest.mark.parametrize(
    "exercise_id", ["hammer_curl", "bicep_curl", "high_knees", "mountain_climber"]
)
def test_bilateral_exercises_declare_side_policy(registry, exercise_id):
    defn = registry.get(exercise_id)
    assert defn.side_policy is not None
    assert defn.side_policy.left_feature in defn.features
    assert defn.side_policy.right_feature in defn.features
