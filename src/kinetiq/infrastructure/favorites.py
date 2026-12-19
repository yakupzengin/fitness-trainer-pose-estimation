"""Persisted exercise favorites (A-03)."""

from __future__ import annotations

from sqlalchemy import Select, delete, select
from sqlalchemy.orm import Session

from kinetiq.catalog.registry import build_registry
from kinetiq.infrastructure.db import ExerciseFavorite


def list_favorites(session: Session, owner_id: str) -> list[str]:
    stmt: Select[tuple[str]] = (
        select(ExerciseFavorite.exercise_id)
        .where(ExerciseFavorite.owner_id == owner_id)
        .order_by(ExerciseFavorite.exercise_id)
    )
    return list(session.scalars(stmt))


def add_favorite(session: Session, owner_id: str, exercise_id: str) -> None:
    if exercise_id not in build_registry().definitions:
        raise ValueError("unknown exercise_id")
    session.merge(ExerciseFavorite(owner_id=owner_id, exercise_id=exercise_id))
    session.commit()


def remove_favorite(session: Session, owner_id: str, exercise_id: str) -> None:
    session.execute(
        delete(ExerciseFavorite).where(
            ExerciseFavorite.owner_id == owner_id,
            ExerciseFavorite.exercise_id == exercise_id,
        )
    )
    session.commit()