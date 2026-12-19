"""Smoke: each v2 definition wires to the correct tracker type."""

import pytest
from tests.fixtures.exercise_catalog import WITNESS_BY_ID

from kinetiq.catalog.registry import build_registry
from kinetiq.domain.tracking import HoldTracker, RepetitionTracker
from kinetiq.domain.tracking.bilateral_tracker import BilateralRepetitionTracker


@pytest.fixture(scope="module")
def registry():
    return build_registry()


@pytest.mark.parametrize("exercise_id", sorted(WITNESS_BY_ID.keys()))
def test_each_exercise_tracker_constructible(registry, exercise_id):
    defn = registry.get(exercise_id)
    if defn.mode == "hold":
        HoldTracker(defn)
    elif defn.side_policy is not None:
        BilateralRepetitionTracker(defn)
    else:
        RepetitionTracker(defn)