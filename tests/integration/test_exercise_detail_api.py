from kinetiq.web.app import create_app


def test_exercise_detail_returns_metadata():
    client = create_app().test_client()
    res = client.get("/api/v1/exercises/squat")
    assert res.status_code == 200
    body = res.get_json()
    assert body["id"] == "squat"
    assert "knee_flexion" in body["features"]


def test_exercise_detail_unknown_returns_404():
    client = create_app().test_client()
    res = client.get("/api/v1/exercises/not_a_real_exercise")
    assert res.status_code == 404
