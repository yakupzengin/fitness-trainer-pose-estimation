from kinetiq.web.app import create_app


def test_finished_workout_exposes_nullable_score(tmp_path):
    client = create_app(db_path=tmp_path / "kinetiq.db").test_client()
    created = client.post("/api/v1/workouts", json={"exercise_id": "squat", "target_reps": 10})
    wid = created.get_json()["id"]
    client.post(f"/api/v1/workouts/{wid}/actions", json={"action": "start"})
    client.post(
        f"/api/v1/workouts/{wid}/samples",
        json={"t_us": 0, "sequence": 0, "features": {"knee_flexion": 175.0}},
    )
    client.post(f"/api/v1/workouts/{wid}/actions", json={"action": "finish"})
    body = client.get(f"/api/v1/workouts/{wid}").get_json()
    assert body["status"] == "finished"
    assert body["score"]["value"] is not None
    assert "rep_completion_ratio" in body["score"]["reason_codes"]