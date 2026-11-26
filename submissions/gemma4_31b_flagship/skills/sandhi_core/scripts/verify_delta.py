#!/usr/bin/env python3
"""Pre-submission patch hygiene & Python syntax verifier (Python 3.13 stdlib only).

Checks inside /workspace (or SANDHI_WORKSPACE / cwd):
1. `py_compile` syntax check on all modified/untracked `.py` files.
2. Protected test & runner config file violations (stripped by Kaggle Phase 2).
3. Untracked workspace files that would leak into `git add -N . && git diff HEAD`.
4. Non-empty diff confirmation.

Output is compact JSON strictly capped under 4,500 chars.
"""
from __future__ import annotations

import json
import os
import py_compile
import subprocess
import sys
from pathlib import Path

MAX_OUTPUT_CHARS = 4400
PROTECTED_EXACT = {
    "conftest.py",
    "pytest.ini",
    ".pytest.ini",
    "pyproject.toml",
    "tox.ini",
    "setup.cfg",
    "sitecustomize.py",
    "usercustomize.py",
    "_swegemma_stubs.py",
}


def is_protected_path(rel_posix: str) -> bool:
    p = rel_posix.lstrip("./")
    parts = p.split("/")
    name = parts[-1]
    if name in PROTECTED_EXACT or name.endswith(".pth"):
        return True
    if name.endswith(".py") and (
        name.startswith("test_")
        or name.endswith("_test.py")
        or any(seg in {"tests", "test", "testing"} for seg in parts[:-1])
    ):
        return True
    return False


def verify_workspace(workspace: Path) -> tuple[int, dict]:
    res = subprocess.run(
        ["git", "-C", str(workspace), "status", "--porcelain"],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        return 1, {"status": "error", "error": res.stderr.strip() or "git status failed"}

    modified: list[str] = []
    untracked: list[str] = []
    protected_violations: list[str] = []
    syntax_errors: list[dict[str, str]] = []

    for raw_line in res.stdout.splitlines():
        if len(raw_line) < 4:
            continue
        code = raw_line[:2]
        path_str = raw_line[3:].strip()
        if " -> " in path_str:
            path_str = path_str.split(" -> ", 1)[1].strip()
        path_str = path_str.strip('"').replace("\\", "/")

        if code == "??":
            untracked.append(path_str)
        else:
            modified.append(path_str)

        if is_protected_path(path_str):
            protected_violations.append(path_str)

        full = workspace / path_str
        if full.is_file() and full.suffix == ".py":
            try:
                py_compile.compile(str(full), doraise=True)
            except py_compile.PyCompileError as exc:
                syntax_errors.append({"file": path_str, "error": str(exc)[:300]})

    diff_stat = subprocess.run(
        ["git", "-C", str(workspace), "diff", "--stat", "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    ).stdout.strip()

    has_source_changes = any(not is_protected_path(f) for f in modified + untracked)
    syntax_ok = len(syntax_errors) == 0
    ok = syntax_ok and len(protected_violations) == 0 and has_source_changes

    payload = {
        "status": "ok" if ok else "fail",
        "syntax_ok": syntax_ok,
        "syntax_errors": syntax_errors,
        "modified_files": modified[:30],
        "untracked_workspace_files": untracked[:20],
        "protected_violations": protected_violations,
        "has_source_changes": has_source_changes,
        "diff_stat": diff_stat[:1500],
    }
    return (0 if ok else 1), payload


def main() -> int:
    workspace = Path(os.environ.get("SANDHI_WORKSPACE", Path.cwd()))
    rc, payload = verify_workspace(workspace)
    out = json.dumps(payload, indent=2)
    if len(out) > MAX_OUTPUT_CHARS:
        out = out[: MAX_OUTPUT_CHARS - 20] + "\n..."
    print(out)
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
