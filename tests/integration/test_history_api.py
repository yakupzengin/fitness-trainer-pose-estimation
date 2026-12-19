from kinetiq.web.app import create_app


def test_history_lists_finished_workout(tmp_path):
    client = create_app(db_path=tmp_path / "kinetiq.db").test_client()
    created = client.post("/api/v1/workouts", json={"exercise_id": "squat"})
    wid = created.get_json()["id"]
    client.post(f"/api/v1/workouts/{wid}/actions", json={"action": "finish"})

    history = client.get("/api/v1/history")
    assert history.status_code == 200
    items = history.get_json()["items"]
    assert len(items) == 1
    assert items[0]["id"] == wid
    assert items[0]["status"] == "finished"