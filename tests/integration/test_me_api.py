from kinetiq.web.app import create_app


def test_me_preferences_round_trip(tmp_path):
    client = create_app(db_path=tmp_path / "kinetiq.db").test_client()
    me = client.get("/api/v1/me")
    assert me.status_code == 200
    assert me.get_json()["preferences"]["locale"] == "tr"

    patched = client.patch(
        "/api/v1/me/preferences",
        json={"display_name": "Yakup", "locale": "en", "theme": "light"},
    )
    assert patched.status_code == 200
    assert patched.get_json()["display_name"] == "Yakup"

    again = client.get("/api/v1/me")
    assert again.get_json()["preferences"]["display_name"] == "Yakup"
    assert again.get_json()["preferences"]["locale"] == "en"


def test_me_summary_counts_finished(tmp_path):
    client = create_app(db_path=tmp_path / "kinetiq.db").test_client()
    created = client.post("/api/v1/workouts", json={"exercise_id": "squat"})
    wid = created.get_json()["id"]
    client.post(f"/api/v1/workouts/{wid}/actions", json={"action": "finish"})
    summary = client.get("/api/v1/me/summary")
    assert summary.status_code == 200
    assert summary.get_json()["finished_workouts"] == 1