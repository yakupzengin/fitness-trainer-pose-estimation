"""Flask application factory (Kinetiq v1 API shell)."""

from __future__ import annotations

import secrets
from pathlib import Path

from flask import Flask, g, jsonify, request

from kinetiq import __version__
from kinetiq.application.workout_runtime import WorkoutRuntime
from kinetiq.application.workouts import WorkoutRegistry, WorkoutSession, WorkoutStatus
from kinetiq.capabilities.probes import run_all_probes


def _score_payload(session: WorkoutSession) -> dict[str, object] | None:
    from kinetiq.domain.assessment import summarize_session

    if session.status != WorkoutStatus.FINISHED:
        return None
    score = summarize_session(session, samples_ingested=session.samples_ingested)
    return {
        "value": score.value,
        "confidence": score.confidence,
        "reason_codes": list(score.reason_codes),
    }


def _workout_payload(session: WorkoutSession) -> dict[str, object]:
    body: dict[str, object] = {
        "id": session.id,
        "status": session.status,
        "exercise_id": session.exercise_id,
        "valid_reps": session.valid_reps,
        "reps_in_set": session.reps_in_set,
        "current_set": session.current_set,
        "completed_sets": session.completed_sets,
        "target_reps": session.target_reps,
        "target_sets": session.target_sets,
        "samples_ingested": session.samples_ingested,
    }
    score = _score_payload(session)
    if score is not None:
        body["score"] = score
    return body


def create_app(db_path: Path | None = None) -> Flask:
    app = Flask(__name__)
    app.config["KINETIQ_VERSION"] = __version__
    registry = WorkoutRegistry()
    app.config["workout_registry"] = registry
    app.config["workout_runtime"] = WorkoutRuntime(registry)

    if db_path is None:
        db_path = Path(app.instance_path) / "kinetiq.db"
    from kinetiq.infrastructure.db import make_engine, make_session_factory

    app.config["db_path"] = db_path
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    from kinetiq.infrastructure.schema import ensure_schema

    ensure_schema(db_path)
    engine = make_engine(db_path)
    app.config["db_session_factory"] = make_session_factory(engine, create_tables=False)

    @app.get("/healthz")
    def healthz():
        return jsonify({"status": "ok", "version": __version__})

    @app.get("/readyz")
    def readyz():
        report = run_all_probes()
        status = "ok" if report.ok else "degraded"
        body = {
            "status": status,
            "capabilities": [r.name for r in report.results if r.ok],
        }
        code = 200 if report.ok else 503
        return jsonify(body), code

    @app.get("/api/v1/exercises")
    def list_exercises_v1():
        from kinetiq.catalog.registry import build_registry

        registry = build_registry()
        items = [
            {
                "id": exercise_id,
                "display_name": registry.get(exercise_id).display_name,
                "mode": registry.get(exercise_id).mode,
            }
            for exercise_id in registry.ids()
        ]
        return jsonify({"items": items})

    @app.get("/api/v1/exercises/<exercise_id>")
    def get_exercise_v1(exercise_id: str):
        from kinetiq.catalog.registry import build_registry

        registry = build_registry()
        if exercise_id not in registry.definitions:
            return jsonify({"code": "not_found", "detail": "Unknown exercise"}), 404
        defn = registry.get(exercise_id)
        return jsonify(
            {
                "id": defn.exercise_id,
                "version": defn.exercise_version,
                "display_name": defn.display_name,
                "mode": defn.mode,
                "camera_view": defn.camera_view,
                "features": list(defn.features.keys()),
                "metadata": defn.metadata,
            }
        )

    @app.before_request
    def attach_guest():
        guest = request.cookies.get("kinetiq_guest")
        needs_guest = (
            request.path.startswith("/api/v1/workouts")
            or request.path.startswith("/api/v1/history")
            or request.path.startswith("/api/v1/me")
        )
        if not guest and needs_guest:
            guest = secrets.token_urlsafe(24)
            g.set_guest_cookie = guest
        g.owner_id = guest or "anonymous"

    @app.after_request
    def persist_guest_cookie(response):
        guest = getattr(g, "set_guest_cookie", None)
        if guest:
            response.set_cookie(
                "kinetiq_guest",
                guest,
                httponly=True,
                samesite="Lax",
                max_age=60 * 60 * 24 * 365,
            )
        return response

    @app.post("/api/v1/workouts")
    def create_workout():
        body = request.get_json(silent=True) or {}
        exercise_id = body.get("exercise_id")
        if not exercise_id:
            return jsonify({"code": "invalid_request", "detail": "exercise_id required"}), 400
        registry: WorkoutRegistry = app.config["workout_registry"]
        owner_id = g.owner_id
        if owner_id == "anonymous":
            return jsonify({"code": "unauthorized", "detail": "guest cookie required"}), 401
        try:
            session = registry.create(
                owner_id,
                exercise_id,
                target_reps=int(body.get("target_reps", 10)),
                target_sets=int(body.get("target_sets", 3)),
            )
        except ValueError as exc:
            return jsonify({"code": "conflict", "detail": str(exc)}), 409
        return jsonify(
            {"id": session.id, "status": session.status, "exercise_id": exercise_id}
        ), 201

    @app.get("/api/v1/workouts/<workout_id>")
    def get_workout(workout_id: str):
        registry: WorkoutRegistry = app.config["workout_registry"]
        try:
            session = registry.get(g.owner_id, workout_id)
        except KeyError:
            from kinetiq.infrastructure.workout_repository import load_finished

            db = app.config["db_session_factory"]()
            try:
                session = load_finished(db, g.owner_id, workout_id)
            finally:
                db.close()
            if session is None:
                return jsonify({"code": "not_found", "detail": "Unknown workout"}), 404
        return jsonify(_workout_payload(session))

    @app.post("/api/v1/workouts/<workout_id>/actions")
    def workout_action(workout_id: str):
        body = request.get_json(silent=True) or {}
        action = body.get("action")
        runtime: WorkoutRuntime = app.config["workout_runtime"]
        owner_id = g.owner_id
        registry = app.config["workout_registry"]
        try:
            registry.get(owner_id, workout_id)
        except KeyError:
            from kinetiq.infrastructure.workout_repository import load_finished

            db = app.config["db_session_factory"]()
            try:
                persisted = load_finished(db, owner_id, workout_id)
            finally:
                db.close()
            if persisted is not None:
                return jsonify({"code": "conflict", "detail": "workout finalized"}), 409
            return jsonify({"code": "not_found", "detail": "Unknown workout"}), 404
        try:
            if action == "start":
                session = runtime.start(owner_id, workout_id)
            elif action == "pause":
                session = runtime.pause(owner_id, workout_id)
            elif action == "resume":
                session = runtime.resume(owner_id, workout_id)
            elif action == "finish":
                session = runtime.finish(owner_id, workout_id)
                from kinetiq.infrastructure.workout_repository import save_finished

                db = app.config["db_session_factory"]()
                try:
                    save_finished(db, session)
                finally:
                    db.close()
            elif action == "end_set":
                session = runtime.end_set(owner_id, workout_id)
            elif action == "begin_set":
                session = runtime.begin_set(owner_id, workout_id)
            else:
                return jsonify({"code": "invalid_request", "detail": "unknown action"}), 400
        except KeyError:
            return jsonify({"code": "not_found", "detail": "Unknown workout"}), 404
        except ValueError as exc:
            return jsonify({"code": "conflict", "detail": str(exc)}), 409
        return jsonify(_workout_payload(session))

    @app.post("/api/v1/workouts/<workout_id>/samples")
    def workout_sample(workout_id: str):
        body = request.get_json(silent=True) or {}
        t_us = body.get("t_us")
        sequence = body.get("sequence")
        features = body.get("features")
        if t_us is None or sequence is None or not isinstance(features, dict):
            detail = "t_us, sequence, features required"
            return jsonify({"code": "invalid_request", "detail": detail}), 400
        runtime: WorkoutRuntime = app.config["workout_runtime"]
        try:
            result = runtime.ingest_sample(
                g.owner_id,
                workout_id,
                t_us=int(t_us),
                sequence=int(sequence),
                features={k: float(v) for k, v in features.items()},
            )
        except KeyError:
            return jsonify({"code": "not_found", "detail": "Unknown workout"}), 404
        except ValueError as exc:
            return jsonify({"code": "conflict", "detail": str(exc)}), 409
        return jsonify(
            {
                "valid_reps": result.valid_reps,
                "active_phase": result.active_phase,
                "hold_ms": result.hold_ms,
                "completed_holds": result.completed_holds,
                "left_reps": result.left_reps,
                "right_reps": result.right_reps,
            }
        )

    @app.post("/api/v1/workouts/<workout_id>/landmarks")
    def workout_landmarks(workout_id: str):
        body = request.get_json(silent=True) or {}
        t_us = body.get("t_us")
        sequence = body.get("sequence")
        landmarks = body.get("landmarks")
        if t_us is None or sequence is None or not isinstance(landmarks, dict):
            detail = "t_us, sequence, landmarks required"
            return jsonify({"code": "invalid_request", "detail": detail}), 400
        registry: WorkoutRegistry = app.config["workout_registry"]
        runtime: WorkoutRuntime = app.config["workout_runtime"]
        try:
            session = registry.get(g.owner_id, workout_id)
        except KeyError:
            return jsonify({"code": "not_found", "detail": "Unknown workout"}), 404
        from kinetiq.vision.features import compute_features_for_exercise

        landmark_map = {str(k): v for k, v in landmarks.items()}
        try:
            features = compute_features_for_exercise(session.exercise_id, landmark_map)
        except (KeyError, ValueError) as exc:
            return jsonify({"code": "invalid_request", "detail": str(exc)}), 400
        try:
            result = runtime.ingest_sample(
                g.owner_id,
                workout_id,
                t_us=int(t_us),
                sequence=int(sequence),
                features=features,
            )
        except KeyError:
            return jsonify({"code": "not_found", "detail": "Unknown workout"}), 404
        except ValueError as exc:
            return jsonify({"code": "conflict", "detail": str(exc)}), 409
        return jsonify(
            {
                "valid_reps": result.valid_reps,
                "active_phase": result.active_phase,
                "features": features,
            }
        )

    def _require_owner():
        if g.owner_id == "anonymous":
            return jsonify({"code": "unauthorized", "detail": "guest cookie required"}), 401
        return None

    @app.get("/api/v1/me")
    def get_me():
        denied = _require_owner()
        if denied:
            return denied
        from kinetiq.infrastructure.preferences import get_or_create_preferences

        db = app.config["db_session_factory"]()
        try:
            prefs = get_or_create_preferences(db, g.owner_id)
        finally:
            db.close()
        return jsonify(
            {
                "guest_ref": g.owner_id[-12:],
                "preferences": {
                    "locale": prefs.locale,
                    "theme": prefs.theme,
                    "units": prefs.units,
                    "display_name": prefs.display_name,
                },
            }
        )

    @app.patch("/api/v1/me/preferences")
    def patch_preferences():
        denied = _require_owner()
        if denied:
            return denied
        body = request.get_json(silent=True) or {}
        from kinetiq.infrastructure.preferences import update_preferences

        db = app.config["db_session_factory"]()
        try:
            prefs = update_preferences(
                db,
                g.owner_id,
                locale=body.get("locale"),
                theme=body.get("theme"),
                units=body.get("units"),
                display_name=body.get("display_name"),
            )
        except ValueError as exc:
            return jsonify({"code": "invalid_request", "detail": str(exc)}), 400
        finally:
            db.close()
        return jsonify(
            {
                "locale": prefs.locale,
                "theme": prefs.theme,
                "units": prefs.units,
                "display_name": prefs.display_name,
            }
        )

    @app.get("/api/v1/me/favorites")
    def list_favorites_v1():
        denied = _require_owner()
        if denied:
            return denied
        from kinetiq.infrastructure.favorites import list_favorites

        db = app.config["db_session_factory"]()
        try:
            ids = list_favorites(db, g.owner_id)
        finally:
            db.close()
        return jsonify({"items": ids})

    @app.put("/api/v1/me/favorites/<exercise_id>")
    def put_favorite(exercise_id: str):
        denied = _require_owner()
        if denied:
            return denied
        from kinetiq.infrastructure.favorites import add_favorite

        db = app.config["db_session_factory"]()
        try:
            add_favorite(db, g.owner_id, exercise_id)
        except ValueError as exc:
            return jsonify({"code": "not_found", "detail": str(exc)}), 404
        finally:
            db.close()
        return jsonify({"exercise_id": exercise_id, "favorite": True})

    @app.delete("/api/v1/me/favorites/<exercise_id>")
    def delete_favorite(exercise_id: str):
        denied = _require_owner()
        if denied:
            return denied
        from kinetiq.infrastructure.favorites import remove_favorite

        db = app.config["db_session_factory"]()
        try:
            remove_favorite(db, g.owner_id, exercise_id)
        finally:
            db.close()
        return "", 204

    @app.delete("/api/v1/me/data")
    def delete_owner_data():
        denied = _require_owner()
        if denied:
            return denied
        from sqlalchemy import delete

        from kinetiq.infrastructure.db import ExerciseFavorite, GuestPreferences, WorkoutRecord

        db = app.config["db_session_factory"]()
        try:
            db.execute(delete(WorkoutRecord).where(WorkoutRecord.owner_id == g.owner_id))
            db.execute(delete(ExerciseFavorite).where(ExerciseFavorite.owner_id == g.owner_id))
            db.execute(delete(GuestPreferences).where(GuestPreferences.owner_id == g.owner_id))
            db.commit()
        finally:
            db.close()
        return "", 204

    @app.get("/api/v1/me/summary")
    def get_me_summary():
        denied = _require_owner()
        if denied:
            return denied
        from kinetiq.infrastructure.stats import owner_summary

        db = app.config["db_session_factory"]()
        try:
            summary = owner_summary(db, g.owner_id)
        finally:
            db.close()
        return jsonify(
            {
                "finished_workouts": summary.finished_workouts,
                "total_valid_reps": summary.total_valid_reps,
            }
        )

    @app.get("/api/v1/history")
    def workout_history():
        if g.owner_id == "anonymous":
            return jsonify({"code": "unauthorized", "detail": "guest cookie required"}), 401
        from kinetiq.infrastructure.history import list_workouts_for_owner

        db = app.config["db_session_factory"]()
        try:
            rows = list_workouts_for_owner(db, g.owner_id)
        finally:
            db.close()
        items = [
            {
                "id": row.id,
                "exercise_id": row.exercise_id,
                "status": row.status,
                "valid_reps": row.valid_reps,
                "target_reps": row.target_reps,
                "finished_at": row.finished_at.isoformat() if row.finished_at else None,
            }
            for row in rows
        ]
        return jsonify({"items": items})

    _register_frontend_shell(app)
    return app


def _register_frontend_shell(app: Flask) -> None:
    """Serve Vite production build when frontend/dist exists."""
    dist = Path(__file__).resolve().parents[3] / "frontend" / "dist"
    if not dist.is_dir():
        return

    from flask import abort, send_from_directory

    @app.get("/", defaults={"ui_path": ""})
    @app.get("/<path:ui_path>")
    def spa(ui_path: str):
        if ui_path.startswith("api/"):
            abort(404)
        asset = dist / ui_path
        if ui_path and asset.is_file():
            return send_from_directory(dist, ui_path)
        return send_from_directory(dist, "index.html")
