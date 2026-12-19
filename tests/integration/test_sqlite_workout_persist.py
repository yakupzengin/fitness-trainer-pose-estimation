from pathlib import Path

from kinetiq.infrastructure.db import WorkoutRecord, make_engine, make_session_factory


def test_workout_record_roundtrip(tmp_path: Path):
    engine = make_engine(tmp_path / "kinetiq.db")
    Session = make_session_factory(engine)
    with Session() as session:
        row = WorkoutRecord(
            id="w1",
            owner_id="guest-a",
            exercise_id="squat",
            status="finished",
            valid_reps=8,
        )
        session.add(row)
        session.commit()
    with Session() as session:
        loaded = session.get(WorkoutRecord, "w1")
        assert loaded is not None
        assert loaded.valid_reps == 8
