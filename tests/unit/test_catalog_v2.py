"""E-01 v2 catalog compiler tests."""

from kinetiq.catalog.predicates import evaluate_predicate
from kinetiq.catalog.registry import DEFINITIONS_DIR, build_registry, validate_all
from kinetiq.catalog.schema import PredicateCompare
from kinetiq.catalog.validate import load_and_validate_definition


def test_squat_v2_definition_loads():
    registry = build_registry()
    squat = registry.get("squat")
    assert squat.schema_version == 2
    assert squat.repetition is not None
    assert squat.repetition.count_on == "return_complete"


def test_invalid_fixture_reports_semantic_path():
    invalid = DEFINITIONS_DIR / "_invalid_duplicate_phase_ref.v2.yaml"
    defn, issues = load_and_validate_definition(invalid)
    assert defn is None
    assert any("missing_phase" in str(issue) or "unknown" in str(issue).lower() for issue in issues)


def test_predicate_compare_evaluates():
    node = PredicateCompare(feature="knee_flexion", op="le", value=100)
    assert evaluate_predicate(node, {"knee_flexion": 90}) is True
    assert evaluate_predicate(node, {"knee_flexion": 110}) is False


def test_validate_all_public_definitions():
    failures = validate_all(include_private=False)
    assert failures == []
