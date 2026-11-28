"""Command-line interface for repocheck."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .checks import check_repo, score


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="repocheck",
        description="Audit local repositories for the basics of a credible public project.",
    )
    parser.add_argument("paths", nargs="*", default=["."], help="repository directories")
    parser.add_argument("--json", action="store_true", help="emit JSON instead of text")
    parser.add_argument("--strict", action="store_true", help="exit 1 if any check fails")
    args = parser.parse_args(argv)

    report = []
    for raw in args.paths:
        path = Path(raw)
        if not path.is_dir():
            print(f"repocheck: not a directory: {raw}")
            return 2
        checks = check_repo(path)
        report.append(
            {"path": str(path), "score": score(checks), "checks": [c.__dict__ for c in checks]}
        )

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for item in report:
            print(f"\n{item['path']} — {item['score']}/8")
            for check in item["checks"]:
                status = "PASS" if check["ok"] else "FAIL"
                print(f"  {status}  {check['name']:<18} {check['detail']}")

    if args.strict and any(not check["ok"] for item in report for check in item["checks"]):
        return 1
    return 0
