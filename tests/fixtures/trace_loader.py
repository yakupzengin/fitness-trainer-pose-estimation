"""Backward-compatible re-export of golden trace helpers."""

from kinetiq.catalog.traces import (
    GoldenTrace,
    golden_trace_dir,
    iter_golden_traces,
    load_trace,
    validate_trace,
)

GOLDEN_DIR = golden_trace_dir()

__all__ = [
    "GOLDEN_DIR",
    "GoldenTrace",
    "golden_trace_dir",
    "iter_golden_traces",
    "load_trace",
    "validate_trace",
]
