"""`coach` command-line entry points."""

from __future__ import annotations

import argparse
import json
import sys

from kinetiq import __version__
from kinetiq.capabilities.probes import run_all_probes


def _cmd_probe(_: argparse.Namespace) -> int:
    report = run_all_probes()
    print(report.to_json())
    return 0 if report.ok else 2


def _cmd_validate_exercises(args: argparse.Namespace) -> int:
    from pathlib import Path

    import yaml

    repo_root = Path(__file__).resolve().parents[2]
    if str(repo_root) not in sys.path:
        sys.path.insert(0, str(repo_root))

    from exercises.loader import DEFINITIONS_DIR, get_available_exercises, validate_exercise_config

    from kinetiq.catalog.registry import DEFINITIONS_DIR as V2_DIR
    from kinetiq.catalog.registry import validate_all

    errors_found = []
    for exercise_id in sorted(get_available_exercises()):
        path = DEFINITIONS_DIR / f"{exercise_id}.yaml"
        config = yaml.safe_load(path.read_text(encoding="utf-8"))
        errors = validate_exercise_config(config)
        if errors:
            errors_found.append((exercise_id, errors))

    v2_failures = validate_all(V2_DIR, include_private=False)

    if args.strict:
        if v2_failures:
            for path, issues in v2_failures:
                for issue in issues:
                    print(f"v2:{path.name}: {issue}", file=sys.stderr)
            return 1

    print(
        json.dumps(
            {
                "legacy_exercises": len(get_available_exercises()),
                "legacy_invalid": len(errors_found),
                "v2_invalid": len(v2_failures),
            }
        )
    )
    return 0


def _cmd_migrate(args: argparse.Namespace) -> int:
    from alembic import command
    from alembic.config import Config

    cfg = Config("alembic.ini")
    target = args.revision or "head"
    command.upgrade(cfg, target)
    return 0


def _cmd_serve(args: argparse.Namespace) -> int:
    from kinetiq.web.app import create_app

    app = create_app()
    app.run(host=args.host, port=args.port, debug=False, use_reloader=False)
    return 0


def _cmd_replay(args: argparse.Namespace) -> int:
    from pathlib import Path

    from kinetiq.domain.replay import replay_golden

    fixture = Path(args.fixture)
    result = replay_golden(fixture)
    print(json.dumps(result, indent=2))
    if args.expect_reps is not None and result.get("valid_reps") != args.expect_reps:
        return 1
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="coach", description="Kinetiq Coach developer CLI")
    parser.add_argument("--version", action="version", version=f"kinetiq-coach {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    probe = sub.add_parser("probe", help="Run local runtime capability probes")
    probe.set_defaults(func=_cmd_probe)

    validate = sub.add_parser("validate-exercises", help="Validate legacy YAML catalog")
    validate.add_argument("--strict", action="store_true")
    validate.set_defaults(func=_cmd_validate_exercises)

    replay = sub.add_parser("replay", help="Replay a golden trace fixture")
    replay.add_argument("--fixture", required=True)
    replay.add_argument("--expect-reps", type=int, default=None)
    replay.set_defaults(func=_cmd_replay)

    migrate = sub.add_parser("migrate", help="Run Alembic migrations")
    migrate.add_argument("--revision", default="head")
    migrate.set_defaults(func=_cmd_migrate)

    serve = sub.add_parser("serve", help="Run Kinetiq API on loopback")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8765)
    serve.set_defaults(func=_cmd_serve)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
