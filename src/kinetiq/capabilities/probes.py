"""Cross-platform runtime probes (no camera, no network)."""

from __future__ import annotations

import importlib.util
import json
import platform
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(slots=True)
class ProbeResult:
    name: str
    ok: bool
    detail: str
    data: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class ProbeReport:
    platform: str
    python: str
    results: list[ProbeResult]

    def to_json(self) -> str:
        return json.dumps(
            {
                "platform": self.platform,
                "python": self.python,
                "results": [asdict(r) for r in self.results],
            },
            indent=2,
        )

    @property
    def ok(self) -> bool:
        return all(r.ok for r in self.results)


def _probe_mediapipe_tasks() -> ProbeResult:
    try:
        import mediapipe as mp
    except ImportError as exc:
        return ProbeResult("mediapipe_tasks", False, f"import failed: {exc}")

    version = getattr(mp, "__version__", "unknown")
    has_tasks = importlib.util.find_spec("mediapipe.tasks.python.vision") is not None
    has_solutions = hasattr(mp, "solutions")
    ok = has_tasks
    detail = "tasks API present" if has_tasks else "tasks API missing (F01)"
    return ProbeResult(
        "mediapipe_tasks",
        ok,
        detail,
        {"version": version, "has_tasks": has_tasks, "has_solutions": has_solutions},
    )


def _probe_pyav() -> ProbeResult:
    if importlib.util.find_spec("av") is None:
        return ProbeResult("pyav", False, "PyAV not installed (optional media group)")
    import av

    return ProbeResult("pyav", True, "PyAV import ok", {"library_versions": av.library_versions})


def _probe_ffmpeg_bundle() -> ProbeResult:
    try:
        import imageio_ffmpeg
    except ImportError as exc:
        return ProbeResult("ffmpeg", False, f"imageio-ffmpeg missing: {exc}")

    exe = imageio_ffmpeg.get_ffmpeg_exe()
    try:
        proc = subprocess.run(
            [exe, "-version"],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        first_line = (
            (proc.stdout or proc.stderr or "").splitlines()[0] if proc.returncode == 0 else ""
        )
        ok = proc.returncode == 0 and bool(first_line)
        return ProbeResult(
            "ffmpeg",
            ok,
            first_line or f"ffmpeg exited {proc.returncode}",
            {"path": exe},
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return ProbeResult("ffmpeg", False, str(exc), {"path": exe})


def _probe_opencv() -> ProbeResult:
    try:
        import cv2
    except ImportError as exc:
        return ProbeResult("opencv", False, f"import failed: {exc}")
    return ProbeResult("opencv", True, "cv2 import ok", {"version": cv2.__version__})


def run_all_probes() -> ProbeReport:
    results = [
        _probe_mediapipe_tasks(),
        _probe_opencv(),
        _probe_ffmpeg_bundle(),
        _probe_pyav(),
    ]
    return ProbeReport(
        platform=platform.platform(),
        python=sys.version.replace("\n", " "),
        results=results,
    )
