from kinetiq.domain.assessment import nullable_score


def test_score_placeholder_is_null_with_reason():
    score = nullable_score()
    assert score.value is None
    assert "insufficient_data" in score.reason_codes