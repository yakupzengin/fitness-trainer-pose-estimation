"""In-memory workout session registry (A-02 foundation)."""

from __future__ import annotations

import secrets
import time
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Dict


class WorkoutStatus(StrEnum):
    CREATED = "created"
    ACTIVE = "active"
    PAUSED = "paused"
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
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)


class WorkoutRegistry:
    def __init__(self) -> None:
        self._by_owner: Dict[str, Dict[str, WorkoutSession]] = {}

    def create(
        self,
        owner_id: str,
        exercise_id: str,
        *,
        target_reps: int = 10,
        target_sets: int = 3,
    ) -> WorkoutSession:
        owner_sessions = self._by_owner.setdefault(owner_id, {})
        open_sessions = [
            s for s in owner_sessions.values() if s.status != WorkoutStatus.FINISHED
        ]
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
        session.updated_at = time.time()
        return session