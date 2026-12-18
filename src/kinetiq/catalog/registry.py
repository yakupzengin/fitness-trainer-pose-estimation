"""Immutable compiled exercise registry."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from kinetiq.catalog.schema import ExerciseDefinitionV2
from kinetiq.catalog.validate import CatalogValidationIssue, load_and_validate_definition

DEFINITIONS_DIR = Path(__file__).parent / "definitions"


@dataclass(frozen=True, slots=True)
class ExerciseRegistry:
    definitions: dict[str, ExerciseDefinitionV2]

    def get(self, exercise_id: str) -> ExerciseDefinitionV2:
        return self.definitions[exercise_id]

    def ids(self) -> list[str]:
        return sorted(self.definitions)


def build_registry(definitions_dir: Path | None = None) -> ExerciseRegistry:
    root = definitions_dir or DEFINITIONS_DIR
    compiled: dict[str, ExerciseDefinitionV2] = {}
    for path in sorted(p for p in root.glob("*.yaml") if not p.name.startswith("_")):
        defn, issues = load_and_validate_definition(path)
        if issues:
            formatted = "; ".join(str(i) for i in issues)
            raise ValueError(f"Invalid definition {path.name}: {formatted}")
        assert defn is not None
        if defn.exercise_id in compiled:
            raise ValueError(f"duplicate exercise_id: {defn.exercise_id}")
        compiled[defn.exercise_id] = defn
    return ExerciseRegistry(compiled)


def validate_all(
    definitions_dir: Path | None = None,
    *,
    include_private: bool = True,
) -> list[tuple[Path, list[CatalogValidationIssue]]]:
    root = definitions_dir or DEFINITIONS_DIR
    failures: list[tuple[Path, list[CatalogValidationIssue]]] = []
    paths = sorted(root.glob("*.yaml"))
    if not include_private:
        paths = [p for p in paths if not p.name.startswith("_")]
    for path in paths:
        _, issues = load_and_validate_definition(path)
        if issues:
            failures.append((path, issues))
    return failures
