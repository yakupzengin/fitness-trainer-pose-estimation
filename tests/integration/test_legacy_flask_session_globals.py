"""Legacy Flask global workout state (F02/F03) — no camera, no network."""

import importlib
import sys

import pytest


@pytest.fixture
def flask_app_module(monkeypatch):
    """Import legacy app with camera initialization disabled."""
    pytest.importorskip("mediapipe")
    pytest.importorskip("cv2")
    monkeypatch.setenv("TF_CPP_MIN_LOG_LEVEL", "3")
    monkeypatch.setattr(
        "pose_estimation.estimation.PoseEstimator.__init__",
        lambda self, *args, **kwargs: None,
        raising=False,
    )

    if "app" in sys.modules:
        mod = importlib.reload(sys.modules["app"])
    else:
        mod = importlib.import_module("app")

    monkeypatch.setattr(mod, "initialize_camera", lambda: True, raising=False)
    return mod


@pytest.mark.legacy_snapshot
def test_two_clients_share_global_workout_state(flask_app_module):
    """F03: second start_exercise overwrites global engine — not session isolated."""
    app = flask_app_module.app
    client_a = app.test_client()
    client_b = app.test_client()

    r1 = client_a.post(
        "/start_exercise",
        json={"exercise_type": "squat", "sets": 1, "reps": 5},
    )
    assert r1.status_code == 200
    assert r1.get_json()["success"] is True

    r2 = client_b.post(
        "/start_exercise",
        json={"exercise_type": "push_up", "sets": 1, "reps": 8},
    )
    assert r2.status_code == 200

    status = client_a.get("/get_status")
    body = status.get_json()
    assert body["exercise_running"] is True
    # Global overwrite: both clients observe the same running workout counters.
    assert body["rep_goal"] == 8
