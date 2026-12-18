"""Timestamped domain samples (engine input)."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class MovementSample:
    t_us: int
    features: dict[str, float]
    quality: dict[str, float] = field(default_factory=dict)
