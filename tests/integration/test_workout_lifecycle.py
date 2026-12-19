"""End-to-end workout API with synthetic feature samples."""

from kinetiq.web.app import create_app


def _cookie_client(tmp_path):
    from kinetiq.web.app import create_app

    return create_app(db_path=tmp_path / "kinetiq.db").test_client()


def test_squat_workout_counts_rep_via_samples(tmp_path):
    client = _cookie_client(tmp_path)
    created = client.post("/api/v1/workouts", json={"exercise_id": "squat", "target_reps": 5})
    workout_id = created.get_json()["id"]
    client.post(f"/api/v1/workouts/{workout_id}/actions", json={"action": "start"})

    samples = [
        (0, 175.0),
        (500_000, 100.0),
        (1_000_000, 85.0),
        (1_200_000, 85.0),
        (1_700_000, 130.0),
        (2_200_000, 175.0),
    ]
    for seq, (t_us, angle) in enumerate(samples):
        res = client.post(
            f"/api/v1/workouts/{workout_id}/samples",
            json={
                "t_us": t_us,
                "sequence": seq,
                "features": {"knee_flexion": angle},
            },
        )
        assert res.status_code == 200

    finish = client.post(f"/api/v1/workouts/{workout_id}/actions", json={"action": "finish"})
    assert finish.status_code == 200
    assert finish.get_json()["valid_reps"] == 1

    blocked = client.post(
        f"/api/v1/workouts/{workout_id}/samples",
        json={"t_us": 3_000_000, "sequence": 99, "features": {"knee_flexion": 175}},
    )
    assert blocked.status_code == 409


def test_owners_isolated(tmp_path):
    from kinetiq.web.app import create_app

    app = create_app(db_path=tmp_path / "a.db")
    a = app.test_client()
    b = app.test_client()
    ra = a.post("/api/v1/workouts", json={"exercise_id": "squat"})
    rb = b.post("/api/v1/workouts", json={"exercise_id": "push_up"})
    id_a = ra.get_json()["id"]
    assert b.get(f"/api/v1/workouts/{id_a}").status_code == 404
    assert b.get(f"/api/v1/workouts/{rb.get_json()['id']}").status_code == 200
