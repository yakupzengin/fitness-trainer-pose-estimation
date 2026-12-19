from kinetiq.web.app import create_app


def _guest_cookie(client) -> str:
    client.get("/api/v1/me")
    raw = client.get_cookie("kinetiq_guest")
    assert raw is not None
    return getattr(raw, "value", raw)


def test_finished_workout_loads_from_db_after_new_app(tmp_path):
    db = tmp_path / "persist.db"
    client_a = create_app(db_path=db).test_client()
    guest = _guest_cookie(client_a)

    created = client_a.post("/api/v1/workouts", json={"exercise_id": "squat", "target_reps": 5})
    wid = created.get_json()["id"]
    client_a.post(f"/api/v1/workouts/{wid}/actions", json={"action": "start"})
    client_a.post(
        f"/api/v1/workouts/{wid}/samples",
        json={"t_us": 0, "sequence": 0, "features": {"knee_flexion": 175.0}},
    )
    client_a.post(f"/api/v1/workouts/{wid}/actions", json={"action": "finish"})

    client_b = create_app(db_path=db).test_client()
    client_b.set_cookie("kinetiq_guest", guest)

    loaded = client_b.get(f"/api/v1/workouts/{wid}")
    assert loaded.status_code == 200
    body = loaded.get_json()
    assert body["status"] == "finished"
    assert body.get("score") is not None

    blocked = client_b.post(f"/api/v1/workouts/{wid}/actions", json={"action": "start"})
    assert blocked.status_code == 409