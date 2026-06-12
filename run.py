#!/usr/bin/env python
"""Cross-platform helper for the Iranian mirror monitor."""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def django_command(*args: str) -> int:
    env = os.environ.copy()
    env.setdefault("DJANGO_SETTINGS_MODULE", "mirror_site.settings")
    return subprocess.call([sys.executable, str(ROOT / "manage.py"), *args], cwd=ROOT, env=env)


def run_setup(_: argparse.Namespace) -> int:
    if django_command("migrate", "--noinput") != 0:
        return 1
    return django_command("seed_mirrors")


def run_serve(args: argparse.Namespace) -> int:
    return django_command("runserver", args.bind)


def run_seed(_: argparse.Namespace) -> int:
    return django_command("seed_mirrors")


def run_scan(args: argparse.Namespace) -> int:
    if args.loop:
        interval = args.interval or 3600
        while True:
            status = django_command("scan_mirrors", "--service", args.service)
            if status != 0:
                return status
            time.sleep(interval)
    return django_command("scan_mirrors", "--service", args.service)


def run_rank(args: argparse.Namespace) -> int:
    return django_command("scan_mirrors", "--service", args.service, "--rank-only")


def run_tests(_: argparse.Namespace) -> int:
    return subprocess.call([sys.executable, "-m", "pytest", "tests"], cwd=ROOT)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Iranian mirror monitor helper")
    sub = parser.add_subparsers(dest="command", required=True)

    setup = sub.add_parser("setup", help="Run migrations and seed mirrors")
    setup.set_defaults(func=run_setup)

    serve = sub.add_parser("serve", help="Start the Django development server")
    serve.add_argument("--bind", default="127.0.0.1:8000")
    serve.set_defaults(func=run_serve)

    seed = sub.add_parser("seed", help="Seed known mirror endpoints")
    seed.set_defaults(func=run_seed)

    scan = sub.add_parser("scan", help="Probe mirrors and store a run")
    scan.add_argument("--service", default="all", help="all, pypi, npm, debian, ubuntu, docker")
    scan.add_argument("--loop", action="store_true", help="Repeat forever")
    scan.add_argument("--interval", type=int, help="Seconds between loop scans")
    scan.set_defaults(func=run_scan)

    rank = sub.add_parser("rank", help="Print current ranking; scans if needed")
    rank.add_argument("--service", default="all")
    rank.set_defaults(func=run_rank)

    test = sub.add_parser("test", help="Run tests")
    test.set_defaults(func=run_tests)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
