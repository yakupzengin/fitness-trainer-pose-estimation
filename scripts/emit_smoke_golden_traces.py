#!/usr/bin/env python3
"""Write smoke golden trace JSON from tests/fixtures/v2_smoke_scenarios.py."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from fixtures.v2_smoke_scenarios import SMOKE_SCENARIOS  # noqa: E402

OUT = ROOT / "tests" / "fixtures" / "golden_traces"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for exercise_id, scenario in sorted(SMOKE_SCENARIOS.items()):
        expected: dict[str, int | str] = {}
        if scenario.expected_valid_reps is not None:
            expected["valid_reps"] = scenario.expected_valid_reps
        if scenario.expected_completed_holds is not None:
            expected["completed_holds"] = scenario.expected_completed_holds
        doc = {
            "schema_version": 1,
            "exercise_id": exercise_id,
            "description": f"Smoke witness for {exercise_id} (generated)",
            "samples": [
                {"t_us": t, "features": features} for t, features in scenario.samples
            ],
            "expected": expected,
        }
        path = OUT / f"{exercise_id}_smoke.v1.json"
        path.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())