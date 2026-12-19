"""Persist finished workouts to SQLite."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy.orm import Session

from kinetiq.application.workouts import WorkoutSession, WorkoutStatus
from kinetiq.infrastructure.db import WorkoutRecord


def save_finished(session: Session, workout: WorkoutSession) -> None:
    if workout.status != WorkoutStatus.FINISHED:
        raise ValueError("only finished workouts are persisted")
    row = WorkoutRecord(
        id=workout.id,
        owner_id=workout.owner_id,
        exercise_id=workout.exercise_id,
        status=workout.status.value,
        valid_reps=workout.valid_reps,
        target_reps=workout.target_reps,
        target_sets=workout.target_sets,
        finished_at=datetime.now(UTC),
    )
    session.merge(row)
    session.commit()