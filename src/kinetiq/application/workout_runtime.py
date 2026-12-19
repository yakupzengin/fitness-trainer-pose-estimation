"""Active workout tracking runtime (in-memory, per owner)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

from kinetiq.application.workouts import WorkoutRegistry, WorkoutSession, WorkoutStatus
from kinetiq.catalog.registry import build_registry
from kinetiq.catalog.schema import ExerciseDefinitionV2
from kinetiq.domain.samples import MovementSample
from kinetiq.domain.tracking import HoldTracker, RepetitionTracker
from kinetiq.domain.tracking.bilateral_tracker import BilateralRepetitionTracker


class _Tracker(Protocol):
    def ingest(self, sample: MovementSample) -> Any: ...


@dataclass(slots=True)
class SampleResult:
    valid_reps: int
    hold_ms: int
    completed_holds: int
    active_phase: str | None
    left_reps: int = 0
    right_reps: int = 0


@dataclass
class _ActiveWorkout:
    session: WorkoutSession
    definition: ExerciseDefinitionV2
    tracker: _Tracker
    epoch: int = 1
    last_sequence: int = -1
    finalized: bool = False


class WorkoutRuntime:
    def __init__(self, registry: WorkoutRegistry) -> None:
        self._registry = registry
        self._active: dict[tuple[str, str], _ActiveWorkout] = {}

    def _build_tracker(self, definition: ExerciseDefinitionV2) -> _Tracker:
        if definition.mode == "hold":
            return HoldTracker(definition)
        if definition.side_policy is not None:
            return BilateralRepetitionTracker(definition)
        return RepetitionTracker(definition)

    def _key(self, owner_id: str, workout_id: str) -> tuple[str, str]:
        return (owner_id, workout_id)

    def bind(self, session: WorkoutSession) -> None:
        catalog = build_registry()
        if session.exercise_id not in catalog.definitions:
            raise ValueError("unknown exercise")
        definition = catalog.get(session.exercise_id)
        key = self._key(session.owner_id, session.id)
        self._active[key] = _ActiveWorkout(
            session=session,
            definition=definition,
            tracker=self._build_tracker(definition),
        )

    def start(self, owner_id: str, workout_id: str) -> WorkoutSession:
        session = self._registry.start(owner_id, workout_id)
        self.bind(session)
        return session

    def get_runtime(self, owner_id: str, workout_id: str) -> _ActiveWorkout:
        key = self._key(owner_id, workout_id)
        runtime = self._active.get(key)
        if runtime is None:
            session = self._registry.get(owner_id, workout_id)
            self.bind(session)
            runtime = self._active[key]
        return runtime

    def _abandon_cycle(self, runtime: _ActiveWorkout) -> None:
        tracker = runtime.tracker
        if isinstance(tracker, (RepetitionTracker, BilateralRepetitionTracker, HoldTracker)):
            tracker.abandon_in_progress_cycle()

    def pause(self, owner_id: str, workout_id: str) -> WorkoutSession:
        runtime = self.get_runtime(owner_id, workout_id)
        session = runtime.session
        if session.status != WorkoutStatus.ACTIVE:
            raise ValueError("invalid transition")
        self._abandon_cycle(runtime)
        runtime.epoch += 1
        runtime.last_sequence = -1
        session.status = WorkoutStatus.PAUSED
        return session

    def resume(self, owner_id: str, workout_id: str) -> WorkoutSession:
        runtime = self.get_runtime(owner_id, workout_id)
        session = runtime.session
        if session.status != WorkoutStatus.PAUSED:
            raise ValueError("invalid transition")
        runtime.epoch += 1
        session.status = WorkoutStatus.ACTIVE
        return session

    def end_set(self, owner_id: str, workout_id: str) -> WorkoutSession:
        runtime = self.get_runtime(owner_id, workout_id)
        session = self._registry.end_set(owner_id, workout_id)
        self._abandon_cycle(runtime)
        runtime.epoch += 1
        runtime.last_sequence = -1
        return session

    def begin_set(self, owner_id: str, workout_id: str) -> WorkoutSession:
        session = self._registry.begin_set(owner_id, workout_id)
        runtime = self.get_runtime(owner_id, workout_id)
        self._abandon_cycle(runtime)
        runtime.epoch += 1
        runtime.last_sequence = -1
        return session

    def finish(self, owner_id: str, workout_id: str) -> WorkoutSession:
        runtime = self.get_runtime(owner_id, workout_id)
        if runtime.finalized:
            return runtime.session
        session = runtime.session
        allowed = {
            WorkoutStatus.ACTIVE,
            WorkoutStatus.PAUSED,
            WorkoutStatus.RESTING,
            WorkoutStatus.CREATED,
        }
        if session.status not in allowed:
            raise ValueError("invalid transition")
        session.status = WorkoutStatus.FINISHED
        runtime.finalized = True
        self._sync_counts(runtime)
        return session

    def _sync_counts(self, runtime: _ActiveWorkout) -> None:
        session = runtime.session
        tracker = runtime.tracker
        if isinstance(tracker, HoldTracker):
            session.valid_reps = tracker.state.completed_holds
        elif isinstance(tracker, BilateralRepetitionTracker):
            session.valid_reps = tracker.state.valid_reps
        elif isinstance(tracker, RepetitionTracker):
            session.valid_reps = tracker.state.valid_reps

    def ingest_sample(
        self,
        owner_id: str,
        workout_id: str,
        *,
        t_us: int,
        sequence: int,
        features: dict[str, float],
    ) -> SampleResult:
        runtime = self.get_runtime(owner_id, workout_id)
        session = runtime.session
        if runtime.finalized or session.status == WorkoutStatus.FINISHED:
            raise ValueError("workout finalized")
        if session.status != WorkoutStatus.ACTIVE:
            raise ValueError("workout not active")
        if sequence <= runtime.last_sequence:
            raise ValueError("stale sequence")
        runtime.last_sequence = sequence
        session.samples_ingested += 1

        state = runtime.tracker.ingest(MovementSample(t_us=t_us, features=features))
        self._sync_counts(runtime)

        if isinstance(runtime.tracker, HoldTracker):
            return SampleResult(
                valid_reps=session.valid_reps,
                hold_ms=state.hold_ms,
                completed_holds=state.completed_holds,
                active_phase=state.active_phase,
            )
        if isinstance(runtime.tracker, BilateralRepetitionTracker):
            return SampleResult(
                valid_reps=state.valid_reps,
                hold_ms=0,
                completed_holds=0,
                active_phase=state.left.active_phase,
                left_reps=state.left.valid_reps,
                right_reps=state.right.valid_reps,
            )
        return SampleResult(
            valid_reps=state.valid_reps,
            hold_ms=0,
            completed_holds=0,
            active_phase=state.active_phase,
        )
