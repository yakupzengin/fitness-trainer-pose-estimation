"""M0-02 capability probe contract."""

from kinetiq.capabilities.probes import run_all_probes


def test_probe_report_serializes():
    report = run_all_probes()
    payload = report.to_json()
    assert "mediapipe_tasks" in payload
    assert report.python


def test_mediapipe_probe_records_tasks_api():
    report = run_all_probes()
    mp = next(r for r in report.results if r.name == "mediapipe_tasks")
    assert "has_tasks" in mp.data
