"""E-03: one deterministic smoke replay witness per catalog exercise."""

import pytest
from tests.fixtures.exercise_catalog import WITNESS_BY_ID
from tests.fixtures.v2_smoke_scenarios import SMOKE_SCENARIOS

from kinetiq.domain.replay import replay_samples


@pytest.mark.parametrize("exercise_id", sorted(WITNESS_BY_ID.keys()))
def test_smoke_replay_matches_expected(exercise_id: str) -> None:
    scenario = SMOKE_SCENARIOS[exercise_id]
    assert scenario.exercise_id == exercise_id
    result = replay_samples(exercise_id, list(scenario.samples))
    if scenario.expected_valid_reps is not None:
        assert result["valid_reps"] == scenario.expected_valid_reps
    if scenario.expected_completed_holds is not None:
        assert result["completed_holds"] == scenario.expected_completed_holds