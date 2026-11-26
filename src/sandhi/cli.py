"""CLI for Sandhi submission validation and packaging."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import json

from sandhi.holdout import push_kaggle_eval_notebook, write_kaggle_eval_notebook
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

    p_nb = sub.add_parser(
        "build-eval-nb",
        help="Validate profiles and build a zero-internet Kaggle 4xL4 holdout evaluation notebook",
    )
    p_nb.add_argument("--mode", choices=("sanity3", "holdout40"), default="sanity3")
    p_nb.add_argument("--draws", type=int, default=1)
    p_nb.add_argument("--profiles", type=Path, nargs="+", required=True)
    p_nb.add_argument("--task-ids", nargs="+", default=None)
    p_nb.add_argument("-o", "--output", type=Path, required=True)

    p_push = sub.add_parser(
        "push-eval-nb",
        help="Validate profiles and push a zero-internet 4xL4 eval notebook via Kaggle REST API",
    )
    p_push.add_argument("--slug", required=True, help="Kaggle kernel slug (e.g. user/sandhi-sanity3-eval)")
    p_push.add_argument("--title", required=True, help="Kaggle notebook title")
    p_push.add_argument("--mode", choices=("sanity3", "holdout40"), default="sanity3")
    p_push.add_argument("--draws", type=int, default=1)
    p_push.add_argument("--profiles", type=Path, nargs="+", required=True)
    p_push.add_argument("--task-ids", nargs="+", default=None)
    p_push.add_argument(
        "--execution-type",
        choices=("SaveAndRunAll", "QuickSave"),
        default="SaveAndRunAll",
    )
    p_push.add_argument("--dry-run", action="store_true")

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

    if args.cmd == "build-eval-nb":
        try:
            embedded = write_kaggle_eval_notebook(
                args.profiles,
                args.output,
                mode=args.mode,
                draws=args.draws,
                task_ids=args.task_ids,
            )
        except ValueError as exc:
            print(f"build-eval-nb failed: {exc}", file=sys.stderr)
            return 1
        names = ", ".join(f"{p.name}({p.model}:{p.bundle_digest})" for p in embedded)
        print(
            f"built: {args.output} mode={args.mode} draws={args.draws} "
            f"profiles=[{names}] ({args.output.stat().st_size} bytes)"
        )
        return 0

    if args.cmd == "push-eval-nb":
        try:
            res = push_kaggle_eval_notebook(
                args.profiles,
                slug=args.slug,
                title=args.title,
                mode=args.mode,
                draws=args.draws,
                task_ids=args.task_ids,
                execution_type=args.execution_type,
                dry_run=args.dry_run,
            )
        except (ValueError, RuntimeError, OSError) as exc:
            print(f"push-eval-nb failed: {exc}", file=sys.stderr)
            return 1
        print(json.dumps(res, indent=2))
        return 0

    return 2
