"""Owner-scoped workout aggregates."""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from kinetiq.infrastructure.db import WorkoutRecord


@dataclass(slots=True, frozen=True)
class OwnerSummary:
    finished_workouts: int
    total_valid_reps: int


def owner_summary(session: Session, owner_id: str) -> OwnerSummary:
    stmt: Select[tuple[int, int | None]] = select(
        func.count(WorkoutRecord.id),
        func.coalesce(func.sum(WorkoutRecord.valid_reps), 0),
    ).where(WorkoutRecord.owner_id == owner_id, WorkoutRecord.status == "finished")
    count, reps = session.execute(stmt).one()
    return OwnerSummary(finished_workouts=int(count), total_valid_reps=int(reps or 0))