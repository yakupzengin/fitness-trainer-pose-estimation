"""Flask application factory (Kinetiq v1 API shell)."""

from __future__ import annotations

import secrets

from flask import Flask, g, jsonify, request

from kinetiq import __version__
from kinetiq.application.workouts import WorkoutRegistry
from kinetiq.capabilities.probes import run_all_probes


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["KINETIQ_VERSION"] = __version__
    app.config["workout_registry"] = WorkoutRegistry()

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
        if not guest and request.path.startswith("/api/v1/workouts"):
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

    return app
