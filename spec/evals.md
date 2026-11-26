# evals.md — Evaluation & Verification

## 1. How to run

**Local fast checks (8 GB PC, < 5s, serial only):**
```bash
python scripts/spec_lint.py --strict
pytest tests/ -v
python -m sandhi validate submissions/gemma4_31b_flagship
python -m sandhi validate submissions/gemma4_e4b_edge
```

**Offline SWE-bench Holdout-40 (Kaggle 4×L4 notebook ONLY — never local):**
- Internet MUST be disabled on 4×L4.
- Always run a 3-task sanity check first (`--task-ids`), then 2 draws of the fixed 40-task holdout (`10 fastapi + 10 requests + 10 httpx + 10 rich`).
- A change counts as a real improvement only if 2-draw mean increases by **>= +2 tasks** (or fixes an observed crash/empty-patch bug without losing mean solves).

## 2. Golden values

Tag every test with its eval ID (`G-01`, `N-01`, `INV-1-T`) so `spec_lint.py` confirms traceability.

| ID | Input | Expected |
|---|---|---|
| G-01 | `verify_delta.py` run on a temp git repo with clean 1-file Python edit + valid syntax | Exit `0`, JSON `"syntax_ok": true`, `"protected_violations": []`, `"untracked_workspace_files": []`, stdout `< 4500` chars |
| G-02 | `sandhi pack` on `submissions/gemma4_31b_flagship` | Valid zip (`testzip() is None`), `agent.yaml` at root, deterministic 12-char SHA-256 digest |

## 3. Invariant tests

One per invariant in `CONTRACT.md`.

| ID | Invariant | Assertion |
|---|---|---|
| INV-1-T | INV-1 | `sandhi.validator.validate_submission_dir` accepts valid 31B/E4B bundles and rejects mixed models, disallowed extensions (`.bin`/`.pyc`), missing `!include`, `..` traversal, and `max_output_tokens > 32768` |
| INV-2-T | INV-2 | Validator rejects bare `{hints}` (demanding `{hints?}`) and rejects `submit_patch` attached to a non-final agent in a `SequentialAgent` |
| INV-3-T | INV-3 | `locate.py` uses Python stdlib only, discovers `async def` and `def` + callers + matching test files, and caps output strictly under `4,500` chars |
| INV-4-T | INV-4 | `spec/smoke.md` and `spec/evals.md` require >= 2-draw Holdout-40 stats before LB submission |
| INV-5-T | INV-5 | `.gitignore` excludes `.env`, `*kaggle.json`, `data/`, `*.parquet`, `*.tgz`, `*.npz`, `*.safetensors`, `*.zip` |
| INV-6-T | INV-6 | Both Track 1 (`gemma-4-31b-it-qat-w4a16-ct`) and Track 2 (`gemma-4-e4b-it-qat-w4a16-ct`) submission profiles exist, validate cleanly, and `LICENSE` is Apache 2.0 |

## 4. Negative tests

| ID | Assertion |
|---|---|
| N-01 | `verify_delta.py` **rejects** a modified Python file containing a `SyntaxError` (`syntax_ok == false`, non-zero exit) |
| N-02 | `verify_delta.py` **flags** modifications to protected files (`tests/test_foo.py`, `pytest.ini`, `conftest.py`) and untracked scratch files in `/workspace` |
| N-03 | `sandhi.validator` **rejects** a submission with an unlisted model alias (e.g., `gemma-4-27b-it`) or path traversal (`../secret.md`) |

## 5. Telemetry & quota accounting

- Log every Kaggle 4×L4 run in `AGENT_LOG.md` with: `bundle_digest`, `model`, `tasks_run`, `resolved`, `empty_patches`, `timeouts`, `wall_minutes`, and `quota_remaining`.
- For every Kaggle LB submission, record `submission_id`, `bundle_digest`, `public_score`, and API `total_bytes` (note Topic 761004: normal 31B runs produce ~84–103 KB; `~3 KB` signals a silent backend crash).

## 6. Pre-submission gate

- [ ] `python scripts/spec_lint.py --strict` passes (0 errors, 0 warnings)
- [ ] `pytest tests/` passes 100%
- [ ] `python -m sandhi validate <submission_dir>` passes with 0 errors
- [ ] 3-task 4×L4 sanity check completed with 0 tool/schema errors
- [ ] 2-draw Holdout-40 mean recorded below and beats previous best
- [ ] `spec/smoke.md` completed and human approval given before burning 1/day LB slot

## 7. Recorded verdicts

### 2026-11-26 — M0 initial scaffold check (pre-4×L4)

| Criterion | Verdict | Evidence |
|---|---|---|
| Local spec lint, unit tests, and dual-track offline validation | PASS | `spec_lint.py --strict`, `pytest tests/`, `sandhi validate` on both profiles |
| 3-task 4×L4 sanity check & Holdout-40 baseline | NOT STARTED | Queued as `M0-EVAL-01`..`M0-EVAL-03` for dedicated project chat |
| Daily Submission #1 queued | NOT STARTED | Queued as `M0-SUB-01` after `M0-EVAL-02` |

**Closes?** No — M0 closes once `M0-EVAL-01`..`M0-SUB-01` complete with recorded 4×L4 evidence.
**Caveats carried forward:** Verify `sandhi_core` skill tool-call reliability on 31B and E4B during `M1-ABL-01` before keeping skills enabled on final submissions.
