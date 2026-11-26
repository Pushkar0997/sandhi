#!/usr/bin/env bash
# spec-gate.sh — Sandhi enforcement entry point (low-RAM & Windows-safe).
set -uo pipefail

PYTHON_BIN=""
for cand in "${SPEC_PYTHON:-}" python python3; do
  [ -z "$cand" ] && continue
  if command -v "$cand" >/dev/null 2>&1 && "$cand" -c "import pytest, yaml" >/dev/null 2>&1; then
    PYTHON_BIN="$cand"
    break
  fi
done
if [ -z "$PYTHON_BIN" ]; then
  if command -v python3 >/dev/null 2>&1; then PYTHON_BIN="python3"; else PYTHON_BIN="python"; fi
fi

FAST_TESTS="${SPEC_FAST_TESTS:-$PYTHON_BIN -m pytest tests/ -q && $PYTHON_BIN -m sandhi validate submissions/gemma4_31b_flagship && $PYTHON_BIN -m sandhi validate submissions/gemma4_e4b_edge}"
FULL_TESTS="${SPEC_FULL_TESTS:-$PYTHON_BIN -m pytest tests/ -v && $PYTHON_BIN -m sandhi validate submissions/gemma4_31b_flagship && $PYTHON_BIN -m sandhi validate submissions/gemma4_e4b_edge}"
SKIP_QUICK="${SPEC_SKIP_QUICK_HOOK:-0}"

cd "${CLAUDE_PROJECT_DIR:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
export PYTHONPATH="${PWD}/src${PYTHONPATH:+:$PYTHONPATH}"
mode="${1:-commit}"

TMP_OUT="${TMPDIR:-/tmp}/spec-gate-$$.out"
trap 'rm -f "$TMP_OUT"' EXIT

run() {
  bash -c "$1" >"$TMP_OUT" 2>&1
  local rc=$?
  [ $rc -ne 0 ] && tail -40 "$TMP_OUT" >&2
  return $rc
}

case "$mode" in
  commit)
    "$PYTHON_BIN" scripts/spec_lint.py || exit 1
    run "$FAST_TESTS" || { echo "spec-gate: fast tests failed — commit blocked" >&2; exit 1; }
    ;;
  ci)
    "$PYTHON_BIN" scripts/spec_lint.py --strict || exit 1
    run "$FULL_TESTS" || exit 1
    ;;
  quick)
    [ "$SKIP_QUICK" = "1" ] && exit 0
    run "$FAST_TESTS" || { echo "Tests are failing after your last edit. Fix before continuing." >&2; exit 2; }
    ;;
  stop)
    input="$(cat)"
    if echo "$input" | grep -q '"stop_hook_active"[[:space:]]*:[[:space:]]*true'; then exit 0; fi
    changed_code="$(git status --porcelain 2>/dev/null \
      | grep -vE '(AGENT_LOG|BRIEF)\.md|spec/|docs/|__pycache__|\.pyc$|\.pytest_cache|dist/|build/|\.cache' \
      | head -1)"
    [ -z "$changed_code" ] && exit 0
    if ! run "$FAST_TESTS"; then
      echo "Do not end the session: fast tests are failing. Fix or record in AGENT_LOG.md." >&2; exit 2
    fi
    if ! git status --porcelain | grep -q 'AGENT_LOG.md'; then
      echo "Code changed but AGENT_LOG.md has no new entry. Add the log entry (including compute/teardown status) and update BRIEF.md." >&2; exit 2
    fi
    ;;
  *) echo "usage: spec-gate.sh commit|ci|quick|stop" >&2; exit 64 ;;
esac
exit 0
