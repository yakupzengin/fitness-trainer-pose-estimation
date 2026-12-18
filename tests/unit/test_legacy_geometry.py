"""Pure geometry helpers on legacy BaseExercise (numeric only)."""

import numpy as np

from exercises.base_exercise import BaseExercise


def test_angle_between_right_angle():
    exercise = BaseExercise({"name": "geom_probe", "angles": {}})
    angle = exercise._angle_between((1, 0), (0, 0), (0, 1))
    assert abs(angle - 90.0) < 0.01


def test_angle_between_degenerate_returns_finite():
    exercise = BaseExercise({"name": "geom_probe", "angles": {}})
    angle = exercise._angle_between((0, 0), (0, 0), (1, 1))
    assert np.isfinite(angle)