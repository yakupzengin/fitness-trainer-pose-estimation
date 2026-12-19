"""SQLite persistence (A-03 foundation)."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import DateTime, Integer, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker


class Base(DeclarativeBase):
    pass


class WorkoutRecord(Base):
    __tablename__ = "workouts"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    owner_id: Mapped[str] = mapped_column(String(128), index=True)
    exercise_id: Mapped[str] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(32))
    valid_reps: Mapped[int] = mapped_column(Integer, default=0)
    target_reps: Mapped[int] = mapped_column(Integer, default=10)
    target_sets: Mapped[int] = mapped_column(Integer, default=3)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class ExerciseFavorite(Base):
    __tablename__ = "exercise_favorites"

    owner_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    exercise_id: Mapped[str] = mapped_column(String(64), primary_key=True)


class GuestPreferences(Base):
    __tablename__ = "guest_preferences"

    owner_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    locale: Mapped[str] = mapped_column(String(8), default="tr")
    theme: Mapped[str] = mapped_column(String(16), default="dark")
    units: Mapped[str] = mapped_column(String(16), default="metric")
    display_name: Mapped[str | None] = mapped_column(String(64), nullable=True)


def make_engine(db_path: Path):
    engine = create_engine(f"sqlite:///{db_path}", future=True)
    return engine


def make_session_factory(engine, *, create_tables: bool = True):
    if create_tables:
        Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
