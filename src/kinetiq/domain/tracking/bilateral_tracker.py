"""Independent left/right repetition tracking."""

from __future__ import annotations

from dataclasses import dataclass

from kinetiq.catalog.schema import (
    ComparisonOp,
    ExerciseDefinitionV2,
    FeatureDef,
    PhaseDef,
    PredicateCompare,
    RepPolicy,
)
from kinetiq.domain.samples import MovementSample
from kinetiq.domain.tracking.repetition_tracker import RepetitionTracker, RepetitionTrackerState


@dataclass(slots=True)
class BilateralTrackerState:
    left: RepetitionTrackerState
    right: RepetitionTrackerState

    @property
    def valid_reps(self) -> int:
        return self.left.valid_reps + self.right.valid_reps


def _side_definition(
    base: ExerciseDefinitionV2,
    *,
    exercise_id: str,
    feature_name: str,
    feature: FeatureDef,
    start_gt: float,
    bottom_le: float,
) -> ExerciseDefinitionV2:
    return ExerciseDefinitionV2(
        schema_version=2,
        exercise_id=exercise_id,
        exercise_version=base.exercise_version,
        mode="repetition",
        camera_view=base.camera_view,
        display_name=base.display_name,
        features={"primary": feature},
        phases={
            "neutral": PhaseDef(
                enter=PredicateCompare(feature="primary", op=ComparisonOp.GT, value=start_gt)
            ),
            "peak": PhaseDef(
                enter=PredicateCompare(feature="primary", op=ComparisonOp.LE, value=bottom_le),
                min_stable_ms=60,
            ),
        },
        repetition=RepPolicy(
            start_phase="neutral",
            excursion_phase="peak",
            return_phase="neutral",
            count_on="return_complete",
            min_cycle_ms=base.repetition.min_cycle_ms if base.repetition else 500,
        ),
        metadata=base.metadata,
    )


class BilateralRepetitionTracker:
    def __init__(self, definition: ExerciseDefinitionV2) -> None:
        if definition.side_policy is None or definition.repetition is None:
            raise ValueError("bilateral repetition requires side_policy and repetition")
        policy = definition.side_policy
        thresholds = definition.metadata.get("rep_thresholds", {})
        start_gt = float(thresholds.get("start_gt", 150))
        bottom_le = float(thresholds.get("bottom_le", 90))
        left_feature = definition.features[policy.left_feature]
        right_feature = definition.features[policy.right_feature]
        self._left = RepetitionTracker(
            _side_definition(
                definition,
                exercise_id=f"{definition.exercise_id}_left",
                feature_name=policy.left_feature,
                feature=left_feature,
                start_gt=start_gt,
                bottom_le=bottom_le,
            )
        )
        self._right = RepetitionTracker(
            _side_definition(
                definition,
                exercise_id=f"{definition.exercise_id}_right",
                feature_name=policy.right_feature,
                feature=right_feature,
                start_gt=start_gt,
                bottom_le=bottom_le,
            )
        )
        self._policy = policy

    @property
    def state(self) -> BilateralTrackerState:
        return BilateralTrackerState(left=self._left.state, right=self._right.state)

    def abandon_in_progress_cycle(self) -> None:
        self._left.abandon_in_progress_cycle()
        self._right.abandon_in_progress_cycle()

    def ingest(self, sample: MovementSample) -> BilateralTrackerState:
        left_sample = MovementSample(
            t_us=sample.t_us,
            features={"primary": float(sample.features.get(self._policy.left_feature, 0.0))},
        )
        right_sample = MovementSample(
            t_us=sample.t_us,
            features={"primary": float(sample.features.get(self._policy.right_feature, 0.0))},
        )
        self._left.ingest(left_sample)
        self._right.ingest(right_sample)
        return self.state
