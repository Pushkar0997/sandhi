"""CLI for Sandhi submission validation and packaging."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from sandhi.validator import pack_submission, validate_submission_dir


def _print_report(report) -> None:
    models = ", ".join(sorted(report.models)) or "<none>"
    print(
        f"sandhi: dir={report.root_dir.name} files={report.file_count} "
        f"bytes={report.total_bytes} model={models} digest={report.bundle_digest}"
    )
    for w in report.warnings:
        print(f"  WARN  [{w.code}] {w.path}: {w.message}")
    for e in report.errors:
        print(f"  ERROR [{e.code}] {e.path}: {e.message}", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="sandhi",
        description="Sandhi — offline validator & packager for Gemma 4 ADK SWE submissions",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_val = sub.add_parser("validate", help="Validate a submission directory against Kaggle rules")
    p_val.add_argument("submission_dir", type=Path)

    p_pack = sub.add_parser("pack", help="Validate and pack a submission directory into a .zip")
    p_pack.add_argument("submission_dir", type=Path)
    p_pack.add_argument("-o", "--output", type=Path, required=True)

    args = parser.parse_args(argv)
    if args.cmd == "validate":
        report = validate_submission_dir(args.submission_dir)
        _print_report(report)
        print(f"status: {'OK' if report.ok else 'FAIL'} ({len(report.errors)} errors, {len(report.warnings)} warnings)")
        return 0 if report.ok else 1

    if args.cmd == "pack":
        report = pack_submission(args.submission_dir, args.output)
        _print_report(report)
        if not report.ok:
            print("pack aborted due to validation errors.", file=sys.stderr)
            return 1
        print(f"packed: {args.output} ({args.output.stat().st_size} bytes, digest={report.bundle_digest})")
        return 0

    return 2
