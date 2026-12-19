"""Timestamp-based hold accumulation (no wall clock)."""

from __future__ import annotations

from dataclasses import dataclass

from kinetiq.catalog.predicates import evaluate_predicate
from kinetiq.catalog.schema import ExerciseDefinitionV2, PhaseDef
from kinetiq.domain.samples import MovementSample


@dataclass(slots=True)
class HoldTrackerState:
    active_phase: str | None
    hold_ms: int
    completed_holds: int
    last_t_us: int | None


class HoldTracker:
    def __init__(self, definition: ExerciseDefinitionV2) -> None:
        if definition.hold is None:
            raise ValueError("definition is not hold mode")
        self._definition = definition
        self._hold = definition.hold
        self._phase_enter_since_us: dict[str, int | None] = {pid: None for pid in definition.phases}
        self._state = HoldTrackerState(
            active_phase=None, hold_ms=0, completed_holds=0, last_t_us=None
        )

    @property
    def state(self) -> HoldTrackerState:
        return self._state

    def reset(self) -> None:
        self._phase_enter_since_us = {pid: None for pid in self._definition.phases}
        self._state = HoldTrackerState(
            active_phase=None, hold_ms=0, completed_holds=0, last_t_us=None
        )

    def abandon_in_progress_cycle(self) -> None:
        for pid in self._phase_enter_since_us:
            self._phase_enter_since_us[pid] = None
        self._state.active_phase = None

    def _phase_matches(self, phase_id: str, phase: PhaseDef, features: dict[str, float]) -> bool:
        if not evaluate_predicate(phase.enter, features):
            return False
        if phase.min_stable_ms <= 0:
            return True
        since = self._phase_enter_since_us.get(phase_id)
        if since is None or self._state.last_t_us is None:
            return False
        return (self._state.last_t_us - since) >= phase.min_stable_ms * 1000

    def _resolve_phase(self, features: dict[str, float]) -> str | None:
        for phase_id, phase in self._definition.phases.items():
            if evaluate_predicate(phase.enter, features):
                if (
                    self._phase_enter_since_us.get(phase_id) is None
                    and self._state.last_t_us is not None
                ):
                    self._phase_enter_since_us[phase_id] = self._state.last_t_us
                if self._phase_matches(phase_id, phase, features):
                    return phase_id
            else:
                self._phase_enter_since_us[phase_id] = None
        return None

    def _credit_holds(self) -> None:
        while self._state.hold_ms >= self._hold.target_ms:
            self._state.hold_ms -= self._hold.target_ms
            self._state.completed_holds += 1

    def ingest(self, sample: MovementSample) -> HoldTrackerState:
        if self._state.last_t_us is not None and sample.t_us < self._state.last_t_us:
            raise ValueError("samples must be monotonic in t_us")

        prev_us = self._state.last_t_us
        prev_phase = self._state.active_phase
        if prev_us is not None and prev_phase == self._hold.active_phase and sample.t_us > prev_us:
            self._state.hold_ms += (sample.t_us - prev_us) // 1000
            self._credit_holds()

        self._state.last_t_us = sample.t_us
        self._state.active_phase = self._resolve_phase(sample.features)
        return self._state
