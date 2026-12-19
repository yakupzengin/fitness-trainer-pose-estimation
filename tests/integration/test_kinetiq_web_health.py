"""Kinetiq web factory smoke tests."""

from kinetiq.web.app import create_app


def test_healthz_ok(tmp_path):
    client = create_app(db_path=tmp_path / "kinetiq.db").test_client()
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_exercises_lists_v2_catalog(tmp_path):
    client = create_app(db_path=tmp_path / "kinetiq.db").test_client()
    response = client.get("/api/v1/exercises")
    assert response.status_code == 200
    items = response.get_json()["items"]
    assert any(item["id"] == "squat" for item in items)