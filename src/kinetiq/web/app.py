"""Flask application factory (Kinetiq v1 API shell)."""

from __future__ import annotations

from flask import Flask, jsonify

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

    return app