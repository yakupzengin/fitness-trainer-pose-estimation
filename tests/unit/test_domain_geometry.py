import math

import pytest

from kinetiq.domain.geometry import GeometryError, angle_degrees


def test_right_angle():
    assert abs(angle_degrees((1, 0), (0, 0), (0, 1)) - 90.0) < 1e-6


def test_degenerate_raises():
    with pytest.raises(GeometryError):
        angle_degrees((0, 0), (0, 0), (1, 1))


def test_collinear_opposite_direction_is_180():
    assert abs(angle_degrees((-1, 0), (0, 0), (1, 0)) - 180.0) < 1e-6