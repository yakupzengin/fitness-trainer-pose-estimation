from kinetiq.web.app import create_app


def test_favorites_toggle(tmp_path):
    client = create_app(db_path=tmp_path / "kinetiq.db").test_client()
    client.get("/api/v1/me")

    assert client.put("/api/v1/me/favorites/squat").status_code == 200
    listed = client.get("/api/v1/me/favorites").get_json()["items"]
    assert "squat" in listed

    assert client.delete("/api/v1/me/favorites/squat").status_code == 204
    assert client.get("/api/v1/me/favorites").get_json()["items"] == []


def test_delete_owner_data_clears_history(tmp_path):
    client = create_app(db_path=tmp_path / "kinetiq.db").test_client()
    client.get("/api/v1/me")
    wid = client.post("/api/v1/workouts", json={"exercise_id": "squat"}).get_json()["id"]
    client.post(f"/api/v1/workouts/{wid}/actions", json={"action": "finish"})

    assert client.delete("/api/v1/me/data").status_code == 204
    assert client.get("/api/v1/history").get_json()["items"] == []