from kinetiq.catalog.registry import build_registry
from kinetiq.vision.features import compute_features


def test_compute_squat_knee_flexion_from_landmarks():
    # Straight leg ~180° at knee; bent ~90°
    straight = {
        "left_hip": (0.0, 0.5),
        "left_knee": (0.0, 0.8),
        "left_ankle": (0.0, 1.0),
    }
    bent = {
        "left_hip": (0.0, 0.5),
        "left_knee": (0.15, 0.75),
        "left_ankle": (0.0, 1.0),
    }
    defn = build_registry().get("squat")
    straight_angle = compute_features(defn, straight)["knee_flexion"]
    bent_angle = compute_features(defn, bent)["knee_flexion"]
    assert straight_angle > bent_angle
    assert straight_angle > 150
    assert bent_angle < 130