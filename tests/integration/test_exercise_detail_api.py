from kinetiq.web.app import create_app


def test_exercise_detail_returns_metadata(tmp_path):
    client = create_app(db_path=tmp_path / "kinetiq.db").test_client()
    res = client.get("/api/v1/exercises/squat")
    assert res.status_code == 200
    body = res.get_json()
    assert body["id"] == "squat"
    assert "knee_flexion" in body["features"]


def test_exercise_detail_unknown_returns_404(tmp_path):
    client = create_app(db_path=tmp_path / "kinetiq.db").test_client()
    res = client.get("/api/v1/exercises/not_a_real_exercise")
    assert res.status_code == 404