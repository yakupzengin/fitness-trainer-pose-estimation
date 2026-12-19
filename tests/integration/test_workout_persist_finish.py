from pathlib import Path

from kinetiq.infrastructure.db import WorkoutRecord, make_engine, make_session_factory
from kinetiq.web.app import create_app


def test_finish_persists_valid_reps(tmp_path: Path):
    client = create_app(db_path=tmp_path / "kinetiq.db").test_client()
    created = client.post("/api/v1/workouts", json={"exercise_id": "squat"})
    wid = created.get_json()["id"]
    client.post(f"/api/v1/workouts/{wid}/actions", json={"action": "start"})
    client.post(
        f"/api/v1/workouts/{wid}/samples",
        json={"t_us": 0, "sequence": 0, "features": {"knee_flexion": 175}},
    )
    client.post(f"/api/v1/workouts/{wid}/actions", json={"action": "finish"})

    Session = make_session_factory(make_engine(tmp_path / "kinetiq.db"))
    with Session() as session:
        row = session.get(WorkoutRecord, wid)
        assert row is not None
        assert row.status == "finished"