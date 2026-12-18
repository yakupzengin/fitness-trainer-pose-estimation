"""Semantic validation beyond pydantic structure checks."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

import yaml
from pydantic import ValidationError

from kinetiq.catalog.landmarks import LANDMARK_NAMES
from kinetiq.catalog.schema import (
    ExerciseDefinitionV2,
    FeatureKind,
    PredicateBetween,
    PredicateCompare,
)


@dataclass(slots=True)
class CatalogValidationIssue:
    path: str
    message: str

    def __str__(self) -> str:
        return f"{self.path}: {self.message}"


def _iter_predicate_feature_refs(node) -> Iterable[str]:
    if isinstance(node, PredicateCompare):
        yield node.feature
    elif isinstance(node, PredicateBetween):
        yield node.feature
    elif hasattr(node, "all"):
        for child in node.all:
            yield from _iter_predicate_feature_refs(child)
    elif hasattr(node, "any"):
        for child in node.any:
            yield from _iter_predicate_feature_refs(child)
    elif hasattr(node, "not_"):
        yield from _iter_predicate_feature_refs(node.not_)


def validate_semantics(defn: ExerciseDefinitionV2) -> list[CatalogValidationIssue]:
    issues: list[CatalogValidationIssue] = []

    feature_ids = set(defn.features)
    if len(feature_ids) != len(defn.features):
        issues.append(CatalogValidationIssue("features", "duplicate feature ids"))

    for feature_id, feature in defn.features.items():
        if feature.kind == FeatureKind.ANGLE_2D and feature.points:
            for point in feature.points:
                if point not in LANDMARK_NAMES:
                    issues.append(
                        CatalogValidationIssue(
                            f"features.{feature_id}.points",
                            f"unknown landmark '{point}'",
                        )
                    )

    for phase_id, phase in defn.phases.items():
        for label, predicate in (("enter", phase.enter), ("exit", phase.exit)):
            if predicate is None:
                continue
            for ref in _iter_predicate_feature_refs(predicate):
                if ref not in feature_ids:
                    issues.append(
                        CatalogValidationIssue(
                            f"phases.{phase_id}.{label}",
                            f"unknown feature reference '{ref}'",
                        )
                    )

    if defn.repetition:
        rep = defn.repetition
        if rep.excursion_phase in {rep.start_phase, rep.return_phase}:
            issues.append(
                CatalogValidationIssue(
                    "repetition.excursion_phase",
                    "excursion phase must differ from start and return phases",
                )
            )

    return issues


def load_and_validate_definition(
    path: Path,
) -> tuple[ExerciseDefinitionV2 | None, list[CatalogValidationIssue]]:
    issues: list[CatalogValidationIssue] = []
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except OSError as exc:
        return None, [CatalogValidationIssue(str(path), f"read error: {exc}")]

    try:
        defn = ExerciseDefinitionV2.model_validate(raw)
    except ValidationError as exc:
        for err in exc.errors():
            loc = ".".join(str(p) for p in err.get("loc", ()))
            issues.append(CatalogValidationIssue(loc or str(path), err.get("msg", "invalid")))
        return None, issues

    issues.extend(validate_semantics(defn))
    if issues:
        return None, issues
    return defn, []
