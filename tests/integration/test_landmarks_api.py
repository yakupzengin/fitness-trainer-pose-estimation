from kinetiq.web.app import create_app


def test_landmarks_sample_counts_squat_rep(tmp_path):
    client = create_app(db_path=tmp_path / "kinetiq.db").test_client()
    created = client.post("/api/v1/workouts", json={"exercise_id": "squat", "target_reps": 5})
    wid = created.get_json()["id"]
    client.post(f"/api/v1/workouts/{wid}/actions", json={"action": "start"})

    straight = {
        "left_hip": [0.0, 0.5],
        "left_knee": [0.0, 0.8],
        "left_ankle": [0.0, 1.0],
    }
    bent = {
        "left_hip": [0.0, 0.5],
        "left_knee": [0.35, 0.76],
        "left_ankle": [0.0, 1.0],
    }
    timeline = [
        (0, straight),
        (500_000, bent),
        (1_000_000, bent),
        (1_200_000, bent),
        (1_700_000, straight),
        (2_200_000, straight),
    ]
    for seq, (t_us, landmarks) in enumerate(timeline):
        res = client.post(
            f"/api/v1/workouts/{wid}/landmarks",
            json={"t_us": t_us, "sequence": seq, "landmarks": landmarks},
        )
        assert res.status_code == 200, res.get_json()

    finish = client.post(f"/api/v1/workouts/{wid}/actions", json={"action": "finish"})
    detail = client.get(f"/api/v1/workouts/{wid}").get_json()
    assert finish.get_json()["valid_reps"] >= 1
    assert detail.get("score", {}).get("value") is not None