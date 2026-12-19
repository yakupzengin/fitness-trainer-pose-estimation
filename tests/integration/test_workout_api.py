from kinetiq.web.app import create_app


def test_create_workout_sets_guest_cookie_and_returns_201(tmp_path):
    client = create_app(db_path=tmp_path / "kinetiq.db").test_client()
    res = client.post("/api/v1/workouts", json={"exercise_id": "squat"})
    assert res.status_code == 201
    assert res.get_json()["exercise_id"] == "squat"
    assert "kinetiq_guest" in res.headers.getlist("Set-Cookie")[0]


def test_duplicate_open_workout_returns_409(tmp_path):
    client = create_app(db_path=tmp_path / "kinetiq.db").test_client()
    client.post("/api/v1/workouts", json={"exercise_id": "squat"})
    second = client.post("/api/v1/workouts", json={"exercise_id": "push_up"})
    assert second.status_code == 409