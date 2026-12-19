from kinetiq.application.workouts import WorkoutSession, WorkoutStatus
from kinetiq.domain.assessment import summarize_session


def test_summarize_no_samples_is_null():
    session = WorkoutSession(
        id="w1",
        owner_id="o1",
        exercise_id="squat",
        status=WorkoutStatus.ACTIVE,
        target_reps=10,
        valid_reps=0,
    )
    score = summarize_session(session, samples_ingested=0)
    assert score.value is None
    assert "no_samples" in score.reason_codes


def test_summarize_rep_ratio():
    session = WorkoutSession(
        id="w1",
        owner_id="o1",
        exercise_id="squat",
        status=WorkoutStatus.FINISHED,
        target_reps=10,
        valid_reps=5,
        samples_ingested=40,
    )
    score = summarize_session(session, samples_ingested=40)
    assert score.value == 0.5
    assert score.confidence == 1.0
    assert "below_target_reps" in score.reason_codes