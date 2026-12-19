#!/usr/bin/env python3
"""Emit v2 catalog YAML files from curated legacy-aligned specs."""

from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "src" / "kinetiq" / "catalog" / "definitions"

RepetitionSpec = dict


def rep_exercise(
    exercise_id: str,
    display_name: str,
    feature_id: str,
    points: list[str],
    *,
    start_gt: float,
    mid_lo: float,
    mid_hi: float,
    bottom_le: float,
    start_phase: str = "neutral",
    mid_phase: str = "moving",
    bottom_phase: str = "peak",
    min_cycle_ms: int = 600,
    camera_view: str = "side",
    muscles: list[str] | None = None,
) -> dict:
    return {
        "schema_version": 2,
        "exercise_id": exercise_id,
        "exercise_version": 1,
        "mode": "repetition",
        "camera_view": camera_view,
        "display_name": display_name,
        "features": {
            feature_id: {
                "kind": "angle_2d",
                "points": points,
                "unit": "degrees",
            }
        },
        "phases": {
            start_phase: {
                "enter": {"feature": feature_id, "op": "gt", "value": start_gt},
            },
            mid_phase: {
                "enter": {
                    "all": [
                        {"feature": feature_id, "op": "le", "value": start_gt},
                        {"feature": feature_id, "op": "gt", "value": bottom_le},
                    ]
                },
                "min_stable_ms": 50,
            },
            bottom_phase: {
                "enter": {"feature": feature_id, "op": "le", "value": bottom_le},
                "min_stable_ms": 80,
            },
        },
        "repetition": {
            "start_phase": start_phase,
            "excursion_phase": bottom_phase,
            "return_phase": start_phase,
            "count_on": "return_complete",
            "min_cycle_ms": min_cycle_ms,
        },
        "metadata": {
            "target_muscles": muscles or [],
            "difficulty": "beginner",
        },
    }


HOLD_SPECS = {
    "plank": {
        "display_name": "Plank",
        "feature": "body_line",
        "points": ["left_shoulder", "left_hip", "left_ankle"],
        "hold_phase": "hold",
        "rest_lt": 140,
        "hold_ge": 165,
        "target_ms": 30_000,
    },
    "wall_sit": {
        "display_name": "Wall Sit",
        "feature": "knee_flexion",
        "points": ["left_hip", "left_knee", "left_ankle"],
        "hold_phase": "hold",
        "rest_gt": 150,
        "hold_le": 100,
        "target_ms": 30_000,
    },
}

LATERAL_RAISE = {
    "schema_version": 2,
    "exercise_id": "lateral_raise",
    "exercise_version": 1,
    "mode": "repetition",
    "camera_view": "front",
    "display_name": "Lateral Raise",
    "features": {
        "shoulder_abduction": {
            "kind": "angle_2d",
            "points": ["left_elbow", "left_shoulder", "left_hip"],
            "unit": "degrees",
        }
    },
    "phases": {
        "down": {"enter": {"feature": "shoulder_abduction", "op": "lt", "value": 30}},
        "top": {
            "enter": {"feature": "shoulder_abduction", "op": "ge", "value": 80},
            "min_stable_ms": 80,
        },
    },
    "repetition": {
        "start_phase": "top",
        "excursion_phase": "down",
        "return_phase": "top",
        "count_on": "return_complete",
        "min_cycle_ms": 800,
    },
    "metadata": {"difficulty": "beginner"},
}

REPETITION_SPECS: list[RepetitionSpec] = [
    rep_exercise(
        "deadlift",
        "Deadlift",
        "hip_hinge",
        ["left_shoulder", "left_hip", "left_knee"],
        start_gt=165,
        mid_lo=100,
        mid_hi=165,
        bottom_le=100,
        min_cycle_ms=1000,
        muscles=["Hamstrings", "Glutes", "Lower Back"],
    ),
    rep_exercise(
        "glute_bridge",
        "Glute Bridge",
        "hip_extension",
        ["left_shoulder", "left_hip", "left_knee"],
        start_gt=150,
        mid_lo=120,
        mid_hi=150,
        bottom_le=120,
        bottom_phase="top",
        start_phase="down",
        mid_phase="lifting",
        min_cycle_ms=800,
        muscles=["Glutes", "Hamstrings"],
    ),
    rep_exercise(
        "lunge",
        "Lunge",
        "front_knee",
        ["left_hip", "left_knee", "left_ankle"],
        start_gt=160,
        mid_lo=100,
        mid_hi=160,
        bottom_le=100,
        min_cycle_ms=1000,
    ),
    rep_exercise(
        "side_lunge",
        "Side Lunge",
        "lead_knee",
        ["left_hip", "left_knee", "left_ankle"],
        start_gt=160,
        mid_lo=100,
        mid_hi=160,
        bottom_le=100,
        min_cycle_ms=1000,
    ),
    rep_exercise(
        "calf_raise",
        "Calf Raise",
        "ankle_flexion",
        ["left_hip", "left_knee", "left_ankle"],
        start_gt=165,
        mid_lo=155,
        mid_hi=165,
        bottom_le=155,
        start_phase="down",
        bottom_phase="up",
        min_cycle_ms=500,
        muscles=["Calves"],
    ),
    rep_exercise(
        "leg_raise",
        "Leg Raise",
        "hip_flexion",
        ["left_shoulder", "left_hip", "left_knee"],
        start_gt=160,
        mid_lo=90,
        mid_hi=160,
        bottom_le=90,
        min_cycle_ms=800,
    ),
    rep_exercise(
        "shoulder_press",
        "Shoulder Press",
        "elbow_flexion",
        ["left_shoulder", "left_elbow", "left_wrist"],
        start_gt=150,
        mid_lo=90,
        mid_hi=150,
        bottom_le=90,
        start_phase="down",
        bottom_phase="top",
        min_cycle_ms=800,
    ),
    rep_exercise(
        "tricep_dip",
        "Tricep Dip",
        "elbow_flexion",
        ["left_shoulder", "left_elbow", "left_wrist"],
        start_gt=150,
        mid_lo=90,
        mid_hi=150,
        bottom_le=90,
        start_phase="up",
        bottom_phase="down",
        min_cycle_ms=800,
    ),
    rep_exercise(
        "jumping_jack",
        "Jumping Jack",
        "arm_spread",
        ["left_elbow", "left_shoulder", "left_hip"],
        start_gt=150,
        mid_lo=30,
        mid_hi=150,
        bottom_le=30,
        start_phase="closed",
        mid_phase="opening",
        bottom_phase="open",
        min_cycle_ms=300,
        camera_view="front",
    ),
]


BILATERAL_SPECS = {
    "hammer_curl": {
        "display_name": "Hammer Curl",
        "left": ["left_shoulder", "left_elbow", "left_wrist"],
        "right": ["right_shoulder", "right_elbow", "right_wrist"],
        "start_gt": 155,
        "bottom_le": 47,
    },
    "bicep_curl": {
        "display_name": "Bicep Curl",
        "left": ["left_shoulder", "left_elbow", "left_wrist"],
        "right": ["right_shoulder", "right_elbow", "right_wrist"],
        "start_gt": 150,
        "bottom_le": 50,
    },
    "high_knees": {
        "display_name": "High Knees",
        "left": ["left_hip", "left_knee", "left_ankle"],
        "right": ["right_hip", "right_knee", "right_ankle"],
        "start_gt": 150,
        "bottom_le": 90,
    },
    "mountain_climber": {
        "display_name": "Mountain Climber",
        "left": ["left_hip", "left_knee", "left_ankle"],
        "right": ["right_hip", "right_knee", "right_ankle"],
        "start_gt": 150,
        "bottom_le": 90,
    },
}


def bilateral_exercise(spec: dict) -> dict:
    eid = spec["exercise_id"]
    return {
        "schema_version": 2,
        "exercise_id": eid,
        "exercise_version": 1,
        "mode": "repetition",
        "camera_view": "front",
        "display_name": spec["display_name"],
        "features": {
            "left_angle": {
                "kind": "angle_2d",
                "points": spec["left"],
                "unit": "degrees",
            },
            "right_angle": {
                "kind": "angle_2d",
                "points": spec["right"],
                "unit": "degrees",
            },
        },
        "side_policy": {
            "mode": "independent",
            "left_feature": "left_angle",
            "right_feature": "right_angle",
        },
        "phases": {
            "neutral": {
                "enter": {
                    "any": [
                        {"feature": "left_angle", "op": "gt", "value": spec["start_gt"]},
                        {"feature": "right_angle", "op": "gt", "value": spec["start_gt"]},
                    ]
                }
            },
            "peak": {
                "enter": {
                    "any": [
                        {"feature": "left_angle", "op": "le", "value": spec["bottom_le"]},
                        {"feature": "right_angle", "op": "le", "value": spec["bottom_le"]},
                    ]
                },
                "min_stable_ms": 60,
            },
        },
        "repetition": {
            "start_phase": "neutral",
            "excursion_phase": "peak",
            "return_phase": "neutral",
            "count_on": "return_complete",
            "min_cycle_ms": 500,
        },
        "metadata": {
            "difficulty": "beginner",
            "rep_thresholds": {
                "start_gt": spec["start_gt"],
                "bottom_le": spec["bottom_le"],
            },
        },
    }


def hold_exercise(name: str, spec: dict) -> dict:
    feature = spec["feature"]
    if "hold_le" in spec:
        phases = {
            "rest": {"enter": {"feature": feature, "op": "gt", "value": spec["rest_gt"]}},
            "hold": {
                "enter": {"feature": feature, "op": "le", "value": spec["hold_le"]},
                "min_stable_ms": 200,
            },
        }
    else:
        phases = {
            "rest": {
                "enter": {"feature": feature, "op": "lt", "value": spec.get("rest_lt", 140)}
            },
            "hold": {
                "enter": {"feature": feature, "op": "ge", "value": spec["hold_ge"]},
                "min_stable_ms": 200,
            },
        }
    return {
        "schema_version": 2,
        "exercise_id": name,
        "exercise_version": 1,
        "mode": "hold",
        "camera_view": "side",
        "display_name": spec["display_name"],
        "features": {
            feature: {
                "kind": "angle_2d",
                "points": spec["points"],
                "unit": "degrees",
            }
        },
        "phases": phases,
        "hold": {
            "active_phase": spec["hold_phase"],
            "target_ms": spec["target_ms"],
        },
        "metadata": {"difficulty": "beginner"},
    }


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    lateral_path = OUT / "lateral_raise.v2.yaml"
    lateral_path.write_text(yaml.safe_dump(LATERAL_RAISE, sort_keys=False), encoding="utf-8")
    print("wrote", lateral_path.name)
    for body in REPETITION_SPECS:
        path = OUT / f"{body['exercise_id']}.v2.yaml"
        path.write_text(yaml.safe_dump(body, sort_keys=False), encoding="utf-8")
        print("wrote", path.name)
    for key, spec in BILATERAL_SPECS.items():
        body = bilateral_exercise({**spec, "exercise_id": key})
        path = OUT / f"{key}.v2.yaml"
        path.write_text(yaml.safe_dump(body, sort_keys=False), encoding="utf-8")
        print("wrote", path.name)
    for name, spec in HOLD_SPECS.items():
        body = hold_exercise(name, spec)
        path = OUT / f"{name}.v2.yaml"
        path.write_text(yaml.safe_dump(body, sort_keys=False), encoding="utf-8")
        print("wrote", path.name)


if __name__ == "__main__":
    main()