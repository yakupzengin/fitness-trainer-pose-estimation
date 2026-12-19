"""Deterministic repetition tracking for v2 catalog definitions."""

from __future__ import annotations

from dataclasses import dataclass

from kinetiq.catalog.predicates import evaluate_predicate
from kinetiq.catalog.schema import ExerciseDefinitionV2, PhaseDef
from kinetiq.domain.samples import MovementSample


@dataclass(slots=True)
class RepetitionTrackerState:
    active_phase: str | None
    valid_reps: int
    last_t_us: int | None


class RepetitionTracker:
    def __init__(self, definition: ExerciseDefinitionV2) -> None:
        if definition.repetition is None:
            raise ValueError("definition is not repetition mode")
        self._definition = definition
        self._rep = definition.repetition
        self._phase_enter_since_us: dict[str, int | None] = {pid: None for pid in definition.phases}
        self._state = RepetitionTrackerState(active_phase=None, valid_reps=0, last_t_us=None)
        self._in_cycle = False
        self._saw_excursion = False
        self._cycle_start_us: int | None = None

    @property
    def state(self) -> RepetitionTrackerState:
        return self._state

    def reset(self) -> None:
        self._phase_enter_since_us = {pid: None for pid in self._definition.phases}
        self._state = RepetitionTrackerState(active_phase=None, valid_reps=0, last_t_us=None)
        self._in_cycle = False
        self._saw_excursion = False
        self._cycle_start_us = None

    def abandon_in_progress_cycle(self) -> None:
        """Drop partial cycle state without changing completed rep count."""
        for pid in self._phase_enter_since_us:
            self._phase_enter_since_us[pid] = None
        self._state.active_phase = None
        self._in_cycle = False
        self._saw_excursion = False
        self._cycle_start_us = None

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
        # Priority follows YAML declaration order.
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

    def ingest(self, sample: MovementSample) -> RepetitionTrackerState:
        if self._state.last_t_us is not None and sample.t_us < self._state.last_t_us:
            raise ValueError("samples must be monotonic in t_us")
        self._state.last_t_us = sample.t_us

        phase = self._resolve_phase(sample.features)
        self._state.active_phase = phase

        if phase == self._rep.start_phase:
            if not self._in_cycle:
                self._in_cycle = True
                self._saw_excursion = False
                self._cycle_start_us = sample.t_us
        if phase == self._rep.excursion_phase and self._in_cycle:
            self._saw_excursion = True
        if (
            phase == self._rep.return_phase
            and self._in_cycle
            and self._saw_excursion
            and self._rep.count_on == "return_complete"
        ):
            elapsed_ms = 0
            if self._cycle_start_us is not None:
                elapsed_ms = (sample.t_us - self._cycle_start_us) // 1000
            if elapsed_ms >= self._rep.min_cycle_ms:
                self._state.valid_reps += 1
            self._in_cycle = False
            self._saw_excursion = False
            self._cycle_start_us = None

        return self._state
