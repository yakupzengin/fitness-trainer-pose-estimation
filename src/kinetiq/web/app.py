"""Flask application factory (Kinetiq v1 API shell)."""

from __future__ import annotations

from flask import Flask, jsonify, request

from kinetiq import __version__
from kinetiq.capabilities.probes import run_all_probes


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["KINETIQ_VERSION"] = __version__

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
    def ensure_guest_profile():
        guest = request.cookies.get("kinetiq_guest")
        if guest:
            return None
        if request.path.startswith("/api/"):
            # Anonymous catalog reads allowed without cookie.
            if request.method == "GET" and request.path.startswith("/api/v1/exercises"):
                return None
        return None

    return app
