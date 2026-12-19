"""Compile catalog features from pose landmarks (V-01)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from kinetiq.catalog.registry import build_registry
from kinetiq.catalog.schema import ExerciseDefinitionV2, FeatureKind
from kinetiq.vision.landmarks import angle_feature


def compute_features(
    definition: ExerciseDefinitionV2,
    landmarks: Mapping[str, Sequence[float]],
) -> dict[str, float]:
    values: dict[str, float] = {}
    for feature_id, feature in definition.features.items():
        if feature.kind == FeatureKind.ANGLE_2D:
            if not feature.points or len(feature.points) != 3:
                raise ValueError(f"feature {feature_id} missing angle points")
            p1, p2, p3 = feature.points
            values[feature_id] = angle_feature(landmarks, p1, p2, p3)
        else:
            raise ValueError(f"unsupported feature kind: {feature.kind}")
    return values


def compute_features_for_exercise(
    exercise_id: str,
    landmarks: Mapping[str, Sequence[float]],
) -> dict[str, float]:
    definition = build_registry().get(exercise_id)
    return compute_features(definition, landmarks)