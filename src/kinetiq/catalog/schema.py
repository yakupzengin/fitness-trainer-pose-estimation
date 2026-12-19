"""Typed exercise catalog schema (v2)."""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationInfo, field_validator, model_validator


class FeatureKind(StrEnum):
    ANGLE_2D = "angle_2d"
    RATIO = "ratio"
    FLAG = "flag"


class ComparisonOp(StrEnum):
    LT = "lt"
    LE = "le"
    GT = "gt"
    GE = "ge"
    EQ = "eq"
    NE = "ne"


class FeatureDef(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: FeatureKind
    points: list[str] | None = None
    unit: Literal["degrees", "ratio", "dimensionless"] = "degrees"
    description: str | None = None

    @field_validator("points")
    @classmethod
    def angle_requires_three_points(
        cls, value: list[str] | None, info: ValidationInfo
    ) -> list[str] | None:
        kind = info.data.get("kind")
        if kind == FeatureKind.ANGLE_2D:
            if not value or len(value) != 3:
                raise ValueError("angle_2d features require exactly three landmark points")
        return value


class PredicateCompare(BaseModel):
    model_config = ConfigDict(extra="forbid")

    feature: str
    op: ComparisonOp
    value: float


class PredicateBetween(BaseModel):
    model_config = ConfigDict(extra="forbid")

    feature: str
    min: float
    max: float

    @model_validator(mode="after")
    def ordered_bounds(self) -> PredicateBetween:
        if self.min > self.max:
            raise ValueError("between.min must be <= between.max")
        return self


class PredicateAll(BaseModel):
    model_config = ConfigDict(extra="forbid")

    all: list[PredicateNode]


class PredicateAny(BaseModel):
    model_config = ConfigDict(extra="forbid")

    any: list[PredicateNode]


class PredicateNot(BaseModel):
    model_config = ConfigDict(extra="forbid")

    not_: PredicateNode = Field(alias="not")


PredicateNode = Annotated[
    PredicateCompare | PredicateBetween | PredicateAll | PredicateAny | PredicateNot,
    Field(discriminator=None),
]


PredicateAll.model_rebuild()
PredicateAny.model_rebuild()
PredicateNot.model_rebuild()


class PhaseDef(BaseModel):
    model_config = ConfigDict(extra="forbid")

    enter: PredicateCompare | PredicateBetween | PredicateAll | PredicateAny | PredicateNot
    exit: (
        PredicateCompare | PredicateBetween | PredicateAll | PredicateAny | PredicateNot | None
    ) = None
    min_stable_ms: int = Field(ge=0, default=0)


class RepPolicy(BaseModel):
    model_config = ConfigDict(extra="forbid")

    start_phase: str
    excursion_phase: str
    return_phase: str
    count_on: Literal["return_complete"] = "return_complete"
    min_cycle_ms: int = Field(ge=0, default=400)


class HoldPolicy(BaseModel):
    model_config = ConfigDict(extra="forbid")

    active_phase: str
    target_ms: int = Field(gt=0)


class SidePolicy(BaseModel):
    model_config = ConfigDict(extra="forbid")

    mode: Literal["independent", "alternating"] = "independent"
    left_feature: str
    right_feature: str


class ExerciseDefinitionV2(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: Literal[2]
    exercise_id: str
    exercise_version: int = Field(ge=1)
    mode: Literal["repetition", "hold"]
    camera_view: Literal["side", "front", "either"] = "either"
    display_name: str
    features: dict[str, FeatureDef]
    phases: dict[str, PhaseDef]
    repetition: RepPolicy | None = None
    hold: HoldPolicy | None = None
    side_policy: SidePolicy | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def mode_policy_consistency(self) -> ExerciseDefinitionV2:
        if self.mode == "repetition" and not self.repetition:
            raise ValueError("repetition mode requires repetition policy")
        if self.mode == "hold" and not self.hold:
            raise ValueError("hold mode requires hold policy")
        for policy in (self.repetition, self.hold):
            if not policy:
                continue
            phase_names = set(self.phases)
            refs = set()
            if self.repetition:
                refs.update(
                    {
                        self.repetition.start_phase,
                        self.repetition.excursion_phase,
                        self.repetition.return_phase,
                    }
                )
            if self.hold:
                refs.add(self.hold.active_phase)
            unknown = refs - phase_names
            if unknown:
                raise ValueError(f"policy references unknown phases: {sorted(unknown)}")
        return self
