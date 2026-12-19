from kinetiq.vision.landmarks import angle_feature


def test_squat_knee_angle_from_landmarks():
    landmarks = {
        "left_hip": (0.4, 0.5),
        "left_knee": (0.4, 0.7),
        "left_ankle": (0.4, 0.9),
    }
    angle = angle_feature(landmarks, "left_hip", "left_knee", "left_ankle")
    assert angle >= 170.0
