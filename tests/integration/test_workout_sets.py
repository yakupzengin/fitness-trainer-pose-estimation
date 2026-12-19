"""Set/rest lifecycle (A-02)."""

from kinetiq.web.app import create_app


def test_pause_mid_cycle_does_not_complete_rep_on_resume(tmp_path):
    client = create_app(db_path=tmp_path / "kinetiq.db").test_client()
    created = client.post("/api/v1/workouts", json={"exercise_id": "squat", "target_reps": 5})
    wid = created.get_json()["id"]
    client.post(f"/api/v1/workouts/{wid}/actions", json={"action": "start"})

    client.post(
        f"/api/v1/workouts/{wid}/samples",
        json={"t_us": 0, "sequence": 0, "features": {"knee_flexion": 175.0}},
    )
    client.post(
        f"/api/v1/workouts/{wid}/samples",
        json={"t_us": 500_000, "sequence": 1, "features": {"knee_flexion": 85.0}},
    )
    client.post(f"/api/v1/workouts/{wid}/actions", json={"action": "pause"})
    client.post(f"/api/v1/workouts/{wid}/actions", json={"action": "resume"})
    client.post(
        f"/api/v1/workouts/{wid}/samples",
        json={"t_us": 1_000_000, "sequence": 2, "features": {"knee_flexion": 175.0}},
    )

    state = client.get(f"/api/v1/workouts/{wid}").get_json()
    assert state["valid_reps"] == 0


def test_end_set_and_begin_set_track_reps_in_set(tmp_path):
    client = create_app(db_path=tmp_path / "kinetiq.db").test_client()
    created = client.post(
        "/api/v1/workouts",
        json={"exercise_id": "squat", "target_reps": 2, "target_sets": 3},
    )
    wid = created.get_json()["id"]
    client.post(f"/api/v1/workouts/{wid}/actions", json={"action": "start"})

    samples = [
        (0, 175.0),
        (500_000, 100.0),
        (1_000_000, 85.0),
        (1_200_000, 85.0),
        (1_700_000, 130.0),
        (2_200_000, 175.0),
    ]
    for seq, (t_us, angle) in enumerate(samples):
        client.post(
            f"/api/v1/workouts/{wid}/samples",
            json={"t_us": t_us, "sequence": seq, "features": {"knee_flexion": angle}},
        )

    assert client.get(f"/api/v1/workouts/{wid}").get_json()["reps_in_set"] == 1

    end = client.post(f"/api/v1/workouts/{wid}/actions", json={"action": "end_set"})
    assert end.get_json()["status"] == "resting"
    assert end.get_json()["completed_sets"] == 1

    begun = client.post(f"/api/v1/workouts/{wid}/actions", json={"action": "begin_set"})
    assert begun.get_json()["status"] == "active"
    assert begun.get_json()["current_set"] == 2
    assert begun.get_json()["reps_in_set"] == 0