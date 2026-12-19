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
        status=str(workout.status),
        valid_reps=workout.valid_reps,
        target_reps=workout.target_reps,
        target_sets=workout.target_sets,
        finished_at=datetime.now(UTC),
    )
    session.merge(row)
    session.commit()


def load_finished(session: Session, owner_id: str, workout_id: str) -> WorkoutSession | None:
    row = session.get(WorkoutRecord, workout_id)
    if row is None or row.owner_id != owner_id or row.status != "finished":
        return None
    samples = max(1, row.valid_reps) if row.valid_reps else 0
    return WorkoutSession(
        id=row.id,
        owner_id=row.owner_id,
        exercise_id=row.exercise_id,
        status=WorkoutStatus.FINISHED,
        valid_reps=row.valid_reps,
        target_reps=row.target_reps,
        target_sets=row.target_sets,
        samples_ingested=samples,
    )