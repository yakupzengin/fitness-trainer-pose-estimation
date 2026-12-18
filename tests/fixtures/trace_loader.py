"""Load and validate golden trace JSON without importing the movement engine."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, TypedDict


class TraceSample(TypedDict, total=False):
    t_us: int
    features: Dict[str, float]
    note: str


class TraceExpected(TypedDict, total=False):
    valid_reps: int
    invalid_reps: int
    terminal_state: str
    events: List[str]


class GoldenTrace(TypedDict):
    schema_version: int
    exercise_id: str
    samples: List[TraceSample]
    expected: TraceExpected
    description: str
    audit_finding: str


SUPPORTED_SCHEMA_VERSIONS = {1}
GOLDEN_DIR = Path(__file__).parent / "golden_traces"


def load_trace(path: Path) -> GoldenTrace:
    data: Dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    validate_trace(data)
    return data  # type: ignore[return-value]


def validate_trace(data: Dict[str, Any]) -> None:
    version = data.get("schema_version")
    if version not in SUPPORTED_SCHEMA_VERSIONS:
        raise ValueError(f"Unsupported schema_version: {version}")

    if not data.get("exercise_id"):
        raise ValueError("exercise_id is required")

    samples = data.get("samples")
    if not isinstance(samples, list) or len(samples) == 0:
        raise ValueError("samples must be a non-empty array")

    prev_t = -1
    for index, sample in enumerate(samples):
        if "t_us" not in sample or "features" not in sample:
            raise ValueError(f"sample[{index}] requires t_us and features")
        t_us = int(sample["t_us"])
        if t_us <= prev_t:
            raise ValueError(f"sample[{index}] t_us must be strictly increasing")
        prev_t = t_us
        if not isinstance(sample["features"], dict):
            raise ValueError(f"sample[{index}].features must be an object")

    expected = data.get("expected")
    if not isinstance(expected, dict):
        raise ValueError("expected object is required")


def iter_golden_traces() -> List[Path]:
    return sorted(GOLDEN_DIR.glob("*.v1.json"))