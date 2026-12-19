"""Pure 2D geometry (finite inputs only)."""

from __future__ import annotations

import math
from collections.abc import Sequence


class GeometryError(ValueError):
    pass


def angle_degrees(
    p1: Sequence[float],
    p2: Sequence[float],
    p3: Sequence[float],
) -> float:
    """Signed-angle magnitude in degrees between segments (p2-p1) and (p2-p3)."""
    if len(p1) < 2 or len(p2) < 2 or len(p3) < 2:
        raise GeometryError("points require x and y")

    ax, ay = float(p1[0]) - float(p2[0]), float(p1[1]) - float(p2[1])
    bx, by = float(p3[0]) - float(p2[0]), float(p3[1]) - float(p2[1])
    norm_a = math.hypot(ax, ay)
    norm_b = math.hypot(bx, by)
    if norm_a == 0.0 or norm_b == 0.0:
        raise GeometryError("degenerate segment length")

    cosine = (ax * bx + ay * by) / (norm_a * norm_b)
    cosine = max(-1.0, min(1.0, cosine))
    return math.degrees(math.acos(cosine))
