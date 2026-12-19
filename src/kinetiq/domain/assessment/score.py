"""Nullable, explainable session scores — not a medical assessment."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True, frozen=True)
class SessionScore:
    """Aggregate quality for a finished workout."""

    value: float | None
    confidence: float | None
    reason_codes: tuple[str, ...]


def nullable_score() -> SessionScore:
    """Placeholder until E-04 metrics and evidence resolver land."""
    return SessionScore(value=None, confidence=None, reason_codes=("insufficient_data",))