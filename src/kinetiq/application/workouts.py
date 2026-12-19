"""In-memory workout session registry (A-02 foundation)."""

from __future__ import annotations

import secrets
import time
from dataclasses import dataclass, field
from enum import StrEnum


class WorkoutStatus(StrEnum):
    CREATED = "created"
    ACTIVE = "active"
    PAUSED = "paused"
    RESTING = "resting"
    FINISHED = "finished"


@dataclass(slots=True)
class WorkoutSession:
    id: str
    owner_id: str
    exercise_id: str
    status: WorkoutStatus = WorkoutStatus.CREATED
    target_reps: int = 10
    target_sets: int = 3
    valid_reps: int = 0
    current_set: int = 1
    completed_sets: int = 0
    set_rep_baseline: int = 0
    samples_ingested: int = 0
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)

    @property
    def reps_in_set(self) -> int:
        return max(0, self.valid_reps - self.set_rep_baseline)


class WorkoutRegistry:
    def __init__(self) -> None:
        self._by_owner: dict[str, dict[str, WorkoutSession]] = {}

    def create(
        self,
        owner_id: str,
        exercise_id: str,
        *,
        target_reps: int = 10,
        target_sets: int = 3,
    ) -> WorkoutSession:
        owner_sessions = self._by_owner.setdefault(owner_id, {})
        open_sessions = [s for s in owner_sessions.values() if s.status != WorkoutStatus.FINISHED]
        if open_sessions:
            raise ValueError("owner already has an open workout")

        session = WorkoutSession(
            id=secrets.token_urlsafe(16),
            owner_id=owner_id,
            exercise_id=exercise_id,
            target_reps=target_reps,
            target_sets=target_sets,
        )
        owner_sessions[session.id] = session
        return session

    def get(self, owner_id: str, workout_id: str) -> WorkoutSession:
        session = self._by_owner.get(owner_id, {}).get(workout_id)
        if not session:
            raise KeyError(workout_id)
        return session

    def start(self, owner_id: str, workout_id: str) -> WorkoutSession:
        session = self.get(owner_id, workout_id)
        if session.status != WorkoutStatus.CREATED:
            raise ValueError("invalid transition")
        session.status = WorkoutStatus.ACTIVE
        session.set_rep_baseline = session.valid_reps
        session.updated_at = time.time()
        return session

    def end_set(self, owner_id: str, workout_id: str) -> WorkoutSession:
        session = self.get(owner_id, workout_id)
        if session.status not in {WorkoutStatus.ACTIVE, WorkoutStatus.PAUSED}:
            raise ValueError("invalid transition")
        session.completed_sets += 1
        session.status = WorkoutStatus.RESTING
        session.updated_at = time.time()
        return session

    def begin_set(self, owner_id: str, workout_id: str) -> WorkoutSession:
        session = self.get(owner_id, workout_id)
        if session.status != WorkoutStatus.RESTING:
            raise ValueError("invalid transition")
        if session.completed_sets >= session.target_sets:
            raise ValueError("all sets completed")
        session.current_set = session.completed_sets + 1
        session.set_rep_baseline = session.valid_reps
        session.status = WorkoutStatus.ACTIVE
        session.updated_at = time.time()
        return session
