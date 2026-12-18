"""Optional harness proof that pytest surfaces failures (M0-01 verify)."""

import os

import pytest


@pytest.mark.harness_smoke
@pytest.mark.skipif(
    os.environ.get("KINETIQ_PYTEST_FAIL_SMOKE") != "1",
    reason="Set KINETIQ_PYTEST_FAIL_SMOKE=1 to verify pytest exits non-zero on failure",
)
def test_intentional_failure_for_harness_verification():
    raise AssertionError("deliberate failure — harness smoke only")
