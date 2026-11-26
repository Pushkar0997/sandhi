#!/usr/bin/env python3
"""Deterministic Python 3.13 stdlib AST symbol, caller, and test locator.

Runs offline inside /workspace in <1.5s, handles both `def` and `async def`,
and caps output strictly under 4,500 chars (below Kaggle's 5,000-char limit).
"""
from __future__ import annotations

import ast
import os
import re
import sys
from pathlib import Path

MAX_OUTPUT_CHARS = 4400
SKIP_DIRS = {
    ".git",
    "__pycache__",
    ".pytest_cache",
    "node_modules",
    "build",
    "dist",
    ".venv",
    "venv",
    ".eggs",
    "docs",
    "site",
}


def iter_py_files(root: Path) -> list[Path]:
    out: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.endswith(".egg-info"))
        for fn in sorted(filenames):
            if fn.endswith(".py"):
                out.append(Path(dirpath) / fn)
    return out


def is_test_file(rel_posix: str) -> bool:
    parts = rel_posix.split("/")
    name = parts[-1]
    return (
        any(p in {"tests", "test", "testing"} for p in parts[:-1])
        or name.startswith("test_")
        or name.endswith("_test.py")
    )


def score_match(name: str, qualname: str, queries: list[str]) -> int:
    name_l = name.lower()
    qual_l = qualname.lower()
    score = 0
    for q in queries:
        ql = q.lower()
        if name_l == ql or qual_l == ql:
            score += 100
        elif qual_l.endswith("." + ql):
            score += 80
        elif ql in name_l:
            score += 40
        elif ql in qual_l:
            score += 20
    return score


def locate(root: Path, queries: list[str]) -> str:
    tokens = [t for q in queries for t in re.split(r"[\s,]+", q.strip()) if len(t) >= 2]
    if not tokens:
        return "Usage: locate.py <symbol_or_keyword> [...]"

    src_hits: list[tuple[int, str, str, int, int, str]] = []
    test_hits: list[tuple[int, str, str, int]] = []
    caller_hits: list[tuple[str, int, str]] = []

    for py_file in iter_py_files(root):
        rel = py_file.relative_to(root).as_posix()
        try:
            text = py_file.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        text_l = text.lower()
        if not any(tok.lower() in text_l for tok in tokens):
            continue
        try:
            tree = ast.parse(text, filename=rel)
        except SyntaxError:
            continue

        in_tests = is_test_file(rel)
        lines = text.splitlines()

        class Visitor(ast.NodeVisitor):
            def __init__(self) -> None:
                self.stack: list[str] = []

            def _record_def(self, node: ast.AST, name: str, kind: str) -> None:
                qual = ".".join(self.stack + [name])
                sc = score_match(name, qual, tokens)
                lineno = getattr(node, "lineno", 1)
                end_lineno = getattr(node, "end_lineno", lineno)
                if sc > 0:
                    if in_tests:
                        test_hits.append((sc, rel, qual, lineno))
                    else:
                        sig = lines[lineno - 1].strip()[:110] if lineno <= len(lines) else ""
                        src_hits.append((sc, rel, f"{kind} {qual}", lineno, end_lineno, sig))
                self.stack.append(name)
                self.generic_visit(node)
                self.stack.pop()

            def visit_ClassDef(self, node: ast.ClassDef) -> None:
                self._record_def(node, node.name, "class")

            def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
                self._record_def(node, node.name, "def")

            def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
                self._record_def(node, node.name, "async def")

            def visit_Call(self, node: ast.Call) -> None:
                if not in_tests and len(caller_hits) < 40:
                    callee = ""
                    if isinstance(node.func, ast.Name):
                        callee = node.func.id
                    elif isinstance(node.func, ast.Attribute):
                        callee = node.func.attr
                    if callee and any(callee.lower() == t.lower().split(".")[-1] for t in tokens):
                        caller = ".".join(self.stack) or "<module>"
                        caller_hits.append((rel, node.lineno, f"{caller} -> {callee}()"))
                self.generic_visit(node)

        Visitor().visit(tree)

    src_hits.sort(key=lambda x: (-x[0], x[1], x[3]))
    test_hits.sort(key=lambda x: (-x[0], x[1], x[3]))

    out_lines = [f"=== SANDHI LOCATE: {' '.join(tokens)} ==="]
    out_lines.append("-- Source Definitions --")
    if src_hits:
        for _, rel, label, s, e, sig in src_hits[:20]:
            out_lines.append(f"  {rel}:{s}-{e}  [{label}]  {sig}")
    else:
        out_lines.append("  (none — try shorter symbol tokens or git grep)")

    if caller_hits:
        out_lines.append("-- Callers --")
        seen_c: set[tuple[str, int]] = set()
        for rel, ln, desc in caller_hits:
            if (rel, ln) in seen_c:
                continue
            seen_c.add((rel, ln))
            out_lines.append(f"  {rel}:{ln}  {desc}")
            if len(seen_c) >= 12:
                break

    out_lines.append("-- Candidate Tests (targeted pytest only) --")
    if test_hits:
        for _, rel, qual, ln in test_hits[:12]:
            out_lines.append(f"  {rel}:{ln}  {qual}")
    else:
        out_lines.append("  (no test definitions matched tokens)")

    result = "\n".join(out_lines)
    if len(result) > MAX_OUTPUT_CHARS:
        result = result[: MAX_OUTPUT_CHARS - 20] + "\n...[truncated]"
    return result


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    root = Path(os.environ.get("SANDHI_WORKSPACE", Path.cwd()))
    print(locate(root, args))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
