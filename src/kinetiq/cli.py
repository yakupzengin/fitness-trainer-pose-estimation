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
    import yaml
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

    v2_failures = [
        (path, issues) for path, issues in validate_all(V2_DIR) if not path.name.startswith("_")
    ]

    if args.strict:
        if errors_found:
            for exercise_id, errors in errors_found:
                print(f"legacy:{exercise_id}: {errors}", file=sys.stderr)
            return 1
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


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="coach", description="Kinetiq Coach developer CLI")
    parser.add_argument("--version", action="version", version=f"kinetiq-coach {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    probe = sub.add_parser("probe", help="Run local runtime capability probes")
    probe.set_defaults(func=_cmd_probe)

    validate = sub.add_parser("validate-exercises", help="Validate legacy YAML catalog")
    validate.add_argument("--strict", action="store_true")
    validate.set_defaults(func=_cmd_validate_exercises)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
