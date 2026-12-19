"""Session-level score aggregation (E-04, explainable, nullable)."""

from __future__ import annotations

from kinetiq.application.workouts import WorkoutSession
from kinetiq.catalog.registry import build_registry
from kinetiq.domain.assessment.score import SessionScore


def summarize_session(
    session: WorkoutSession,
    *,
    samples_ingested: int,
) -> SessionScore:
    if samples_ingested <= 0:
        return SessionScore(value=None, confidence=None, reason_codes=("no_samples",))

    definition = build_registry().get(session.exercise_id)
    if definition.mode == "hold":
        target = definition.hold.target_ms if definition.hold else 0
        if target <= 0:
            return SessionScore(
                value=None,
                confidence=0.3,
                reason_codes=("unsupported_hold_target",),
            )
        # valid_reps stores completed holds on finish for hold mode
        ratio = min(1.0, session.valid_reps / max(1, session.target_reps))
        confidence = min(1.0, samples_ingested / 30)
        return SessionScore(
            value=round(ratio, 3),
            confidence=round(confidence, 2),
            reason_codes=("hold_completion_ratio",),
        )

    if session.target_reps <= 0:
        return SessionScore(value=None, confidence=0.2, reason_codes=("invalid_target",))

    ratio = min(1.0, session.valid_reps / session.target_reps)
    confidence = min(1.0, samples_ingested / 20)
    codes: list[str] = ["rep_completion_ratio"]
    if session.valid_reps < session.target_reps:
        codes.append("below_target_reps")
    return SessionScore(
        value=round(ratio, 3),
        confidence=round(confidence, 2),
        reason_codes=tuple(codes),
    )