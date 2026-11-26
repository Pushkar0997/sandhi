---
name: sandhi-core
description: >-
  Zero-dependency Python 3.13 stdlib tools for fast AST symbol/caller/test
  localization (locate.py) and pre-submission syntax, protected-file, and diff
  hygiene verification (verify_delta.py) inside /workspace.
---

# sandhi-core

Use these two deterministic scripts to save tool calls and prevent broken patches:

1. **`scripts/locate.py <query> [query2 ...]`**
   - Scans Python files under `/workspace` with `ast` (handles `def`, `async def`, `class`, methods, call references, and matching `tests/` files).
   - Prints ranked `filepath:start-end` slices, signatures, callers, and candidate pytest targets in <= 4,500 chars.
   - Example args: `FastAPI.include_router response_model`

2. **`scripts/verify_delta.py`**
   - Runs `py_compile` on every modified `.py` file in `/workspace`, checks `git status` for forbidden edits to protected test/config files or stray untracked files in `/workspace`, and prints a compact JSON summary (<= 4,500 chars) before calling `submit_patch`.
