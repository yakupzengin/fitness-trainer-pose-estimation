"""Safe predicate evaluation over numeric feature maps."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from kinetiq.catalog.schema import (
    PredicateAll,
    PredicateAny,
    PredicateBetween,
    PredicateCompare,
    PredicateNot,
)


class PredicateEvaluationError(ValueError):
    pass


def _compare(op: str, left: float, right: float) -> bool:
    if op == "lt":
        return left < right
    if op == "le":
        return left <= right
    if op == "gt":
        return left > right
    if op == "ge":
        return left >= right
    if op == "eq":
        return left == right
    if op == "ne":
        return left != right
    raise PredicateEvaluationError(f"unsupported op: {op}")


def evaluate_predicate(node: Any, features: Mapping[str, float]) -> bool:
    if isinstance(node, PredicateCompare):
        if node.feature not in features:
            return False
        return _compare(node.op.value, float(features[node.feature]), float(node.value))
    if isinstance(node, PredicateBetween):
        if node.feature not in features:
            return False
        value = float(features[node.feature])
        return node.min <= value <= node.max
    if isinstance(node, PredicateAll):
        return all(evaluate_predicate(child, features) for child in node.all)
    if isinstance(node, PredicateAny):
        return any(evaluate_predicate(child, features) for child in node.any)
    if isinstance(node, PredicateNot):
        return not evaluate_predicate(node.not_, features)
    raise PredicateEvaluationError(f"unsupported predicate node: {type(node)}")
