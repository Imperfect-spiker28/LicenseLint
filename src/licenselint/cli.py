"""Command-line interface for LicenseLint."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from .checker import check_repository_license


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="licenselint",
        description="Identify repository SPDX licenses and enforce license compatibility in CI.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    p_chk = sub.add_parser("check", help="Check repository license file and manifest consistency")
    p_chk.add_argument("path", default=".", nargs="?", help="Repository directory (default: .)")
    p_chk.add_argument("--allow", default=None, help="Comma-separated allowed SPDX IDs (e.g. MIT,Apache-2.0)")
    p_chk.add_argument("--fail-on-error", action="store_true", help="Exit 1 when any finding exists")
    p_chk.add_argument("--json", action="store_true", help="Emit JSON output")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "check":
        allowed = [x.strip() for x in args.allow.split(",")] if args.allow else None
        try:
            report = check_repository_license(args.path, allowed_spdx=allowed)
        except FileNotFoundError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2

        if args.json:
            print(
                json.dumps(
                    {
                        "target": report.target,
                        "detected_spdx": report.detected_spdx,
                        "license_file": report.license_file,
                        "findings": [
                            {
                                "rule_id": f.rule_id,
                                "severity": f.severity,
                                "file": f.file,
                                "message": f.message,
                            }
                            for f in report.findings
                        ],
                    },
                    indent=2,
                )
            )
        else:
            print(f"License: {report.detected_spdx or 'UNKNOWN'} | Findings: {len(report.findings)}")
            for f in report.findings:
                print(f"[{f.severity}] {f.rule_id} {f.file}: {f.message}")

        if args.fail_on_error and report.findings:
            return 1
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
