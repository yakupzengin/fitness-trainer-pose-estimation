"""Coach CLI smoke tests."""

from kinetiq.cli import main


def test_coach_probe_exits_zero_or_two():
    code = main(["probe"])
    assert code in (0, 2)
