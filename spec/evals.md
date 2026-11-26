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
- Internet MUST be disabled on 4×L4 (`enableInternet=false`, `machineShape=NvidiaL4`, `isPrivate=true`).
- Always run the 3-task sanity check first (`sanity3`: `fastapi_11194`, `rich_2725`, `httpx_3672`), then 2 draws of the fixed 40-task doubly-verified sound holdout (`16 fastapi + 16 rich + 7 requests + 1 httpx`, sampled deterministically from the 114 sound tasks where empty patch fails and gold patch passes in both Docker and the Kaggle scorer-like sandbox; note `tasks.jsonl` contains only 7 sound `requests` and 1 sound `httpx` task).
- A change counts as a real improvement only if 2-draw mean increases by **>= +2 tasks** (or fixes an observed crash/empty-patch bug without losing mean solves).

## 2. Golden values

Tag every test with its eval ID (`G-01`, `N-01`, `INV-1-T`) so `spec_lint.py` confirms traceability.

| ID | Input | Expected |
|---|---|---|
| G-01 | `verify_delta.py` run on a temp git repo with clean 1-file Python edit + valid syntax | Exit `0`, JSON `"syntax_ok": true`, `"protected_violations": []`, `"untracked_workspace_files": []`, stdout `< 4500` chars |
| G-02 | `sandhi pack` on `submissions/gemma4_31b_flagship` | Valid zip (`testzip() is None`), `agent.yaml` at root, deterministic 12-char SHA-256 digest |
| G-03 | `sandhi.holdout.build_kaggle_eval_notebook` on 31B + E4B profiles (`holdout40`, 2 draws) | 40 unique stratified sound tasks (`16/16/7/1`), all code cells `ast.parse`-valid, byte-exact bundle digest round-trip, `enableInternet=False` and `isPrivate=True` in Kaggle payload |
| G-04 | `sandhi.holdout.push_kaggle_eval_notebook` (`--dry-run` + mocked `/api/v1/kernels/push`) | Serializes all 6 data sources (`competition`, 3 `datasets`, 2 `models`), enforces `enableInternet=False` + `isPrivate=True`, and checks `invalid*Sources` |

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
| N-04 | `sandhi.holdout.build_kaggle_eval_notebook` **refuses** to embed any submission bundle violating `INV-1` or `INV-2` |
| N-05 | `sandhi.holdout.push_kaggle_eval_notebook` **fails cleanly** when Kaggle REST credentials are absent or Kaggle reports `invalid*Sources` |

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

### 2026-11-26 — M0-EVAL-01 offline holdout generator & Kaggle MCP probe (pre-REST push)

| Criterion | Verdict | Evidence |
|---|---|---|
| Local spec lint, 15 unit tests (`INV-1..6`, `G-01..04`, `N-01..05`), dual-track validate/pack | PASS | `spec_lint.py --strict` (0 errors, 0 warnings), `pytest tests/ -v` (15 passed), `sandhi validate` & `sandhi pack` on 31B (`385763ce7286`, canonical POSIX sort) and E4B (`7a4fe54a041b`) |
| Stratified Holdout-40 notebook & REST push dry-run (`enableInternet=False`, `isPrivate=True`, `NvidiaL4`, all 6 inputs) | PASS | `notebooks/sandhi_sanity3_eval.ipynb`, `notebooks/sandhi_holdout40_eval.ipynb`, `sandhi push-eval-nb --dry-run`, `test_G03` & `test_G04` |
| Live Kaggle 4×L4 data-source mount & sanity3/Holdout-40 execution | BLOCKED (upstream MCP bug) | Confirmed `Kaggle/kaggle-cli#1140` (`save_notebook` drops all `*DataSources`; 0-GPU CPU probes v3/v4 mounted `TOP: []`); v9 QuickSaved cleanly (`0s` GPU used); unblocked once `KAGGLE_API_TOKEN` or `~/.kaggle/kaggle.json` is set for `sandhi push-eval-nb` |

**Closes?** No — `M0-EVAL-01` code/notebooks are verified locally and QuickSaved on Kaggle; live 4×L4 execution (`M0-EVAL-02`/`M0-EVAL-03`) awaits `KAGGLE_API_TOKEN` (or UI input attachment) for `sandhi push-eval-nb`.
