"""Read models for workout history."""

from __future__ import annotations

from sqlalchemy import Select, desc, select
from sqlalchemy.orm import Session

from kinetiq.infrastructure.db import WorkoutRecord


def list_workouts_for_owner(
    session: Session, owner_id: str, *, limit: int = 50
) -> list[WorkoutRecord]:
    stmt: Select[tuple[WorkoutRecord]] = (
        select(WorkoutRecord)
        .where(WorkoutRecord.owner_id == owner_id)
        .order_by(desc(WorkoutRecord.finished_at), desc(WorkoutRecord.created_at))
        .limit(limit)
    )
    return list(session.scalars(stmt))