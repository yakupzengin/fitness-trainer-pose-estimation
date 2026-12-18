"""PyAV presentation timestamp probe (M0-02 evidence)."""

import importlib.util

import numpy as np
import pytest


@pytest.mark.skipif(importlib.util.find_spec("av") is None, reason="PyAV not installed")
def test_pyav_reads_monotonic_pts_from_short_mp4(tmp_path):
    import av
    import imageio.v3 as iio

    path = tmp_path / "blank.mp4"
    frames = [np.zeros((120, 160, 3), dtype=np.uint8) for _ in range(6)]
    iio.imwrite(path, frames, fps=30, codec="libx264")

    pts_values: list[int] = []
    with av.open(str(path)) as container:
        for frame in container.decode(video=0):
            if frame.pts is not None:
                pts_values.append(int(frame.pts))

    assert len(pts_values) >= 3
    assert pts_values == sorted(pts_values)
