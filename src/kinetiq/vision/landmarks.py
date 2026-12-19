"""Landmark dict → feature values (V-01)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from kinetiq.domain.geometry import GeometryError, angle_degrees


def _point(landmarks: Mapping[str, Sequence[float]], name: str) -> tuple[float, float]:
    if name not in landmarks:
        raise KeyError(name)
    coords = landmarks[name]
    return float(coords[0]), float(coords[1])


def angle_feature(
    landmarks: Mapping[str, Sequence[float]],
    p1: str,
    p2: str,
    p3: str,
) -> float:
    try:
        return angle_degrees(_point(landmarks, p1), _point(landmarks, p2), _point(landmarks, p3))
    except GeometryError as exc:
        raise ValueError(str(exc)) from exc
