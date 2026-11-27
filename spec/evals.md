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
**Caveats carried forward:** Verify `sandhi-core` skill tool-call reliability on 31B and E4B during `M1-ABL-01` before keeping skills enabled on final submissions.

### 2026-11-26 — M0-EVAL-01/02/03 & M2-E4B-01 Completed 2-Draw Holdout-40 Verdicts

| Criterion | Verdict | Evidence |
|---|---|---|
| Local spec lint, 15 unit tests (`INV-1..6`, `G-01..04`, `N-01..05`), dual-track validate/pack | PASS | `spec_lint.py --strict` (0 errors, 0 warnings), `pytest tests/ -v` (15 passed), GitHub Actions Linux CI `spec-gate` green; 31B (`0657e72e2feb`), E4B v1 (`7a4fe54a041b`), E4B v2 (`459798db7d0c`) |
| `M0-EVAL-01` — Zero-internet Kaggle 4×L4 Holdout-40 harness & `sanity3` verification | **PASS** | `240` Holdout-40 runs + `9` `sanity3` runs across `sandhi-sanity3-eval` v11–13, `sandhi-holdout40-e4b` v2, `sandhi-holdout40-31b` v2, `sandhi-holdout40-e4b-v2` v2: `0` harness/schema crashes, `enableInternet=False`, `isPrivate=True`, `4× NVIDIA L4 (88.1 GiB)`, scorer-like `cp313` sandbox (`99` wheels) |
| `M0-EVAL-02` — 31B Flagship 2-draw Holdout-40 baseline (`gemma4_31b_flagship`, `0657e72e2feb`, `sandhi-holdout40-31b` v2) | **PASS** | **Draw 1: `19/40` (`47.5%`), Draw 2: `19/40` (`47.5%`), Mean: `19.0 ± 0.0 / 40` (`47.5%`), Pass@2 union: `21/40` (`52.5%`, 17 both / 2 d1 / 2 d2)**; per-repo: `httpx 2/2 (100.0%)`, `requests 10/14 (71.4%)`, `rich 15/32 (46.9%)`, `fastapi 11/32 (34.4%)`; `edit_error_rate = 8.21%` (`16/195`), `skill_calls = 0/80`, `empty_patches = 10/80 (12.5%)`, `timeouts = 11/80 (13.75%, 8m cap)`, `mean_s = 303.3s` (`proj_120_h = 10.36h`), `412.1m` wall time |
| `M0-EVAL-03` — E4B v1 2-draw Holdout-40 baseline (`gemma4_e4b_edge`, `7a4fe54a041b`, `sandhi-holdout40-e4b` v2) | **PASS** | **Draw 1: `6/40` (`15.0%`), Draw 2: `5/40` (`12.5%`), Mean: `5.5 ± 0.5 / 40` (`13.75%`), Pass@2 union: `8/40` (`20.0%`)**; per-repo: `requests 6/14 (42.9%)`, `rich 3/32 (9.4%)`, `fastapi 2/32 (6.3%)`, `httpx 0/2`; `empty_patches = 5/80 (6.25%)`, `timeouts = 1/80 (1.25%)`, `edit_error_rate = 51.97%` (`132/254`), `mean_s = 81.9s` (`proj_120_h = 2.98h`), `116.3m` wall time |
| `M2-E4B-01` — E4B v2 `SequentialAgent` 2-draw Holdout-40 (`gemma4_e4b_edge_v2`, `459798db7d0c`, `sandhi-holdout40-e4b-v2` v2) | **PASS (+2.0 tasks mean — PROMOTED)** | **Draw 1: `9/40` (`22.5%`), Draw 2: `6/40` (`15.0%`), Mean: `7.5 ± 1.5 / 40` (`18.75%`, `+2.0` tasks / `+36.4%` relative vs v1!), Pass@2 union: `10/40` (`25.0%`)**; gained `requests_7328`, `requests_7427`, `rich_3454` (lost only `rich_2725`); per-repo: `requests 9/14 (64.3%)`, `rich 4/32 (12.5%)`, `fastapi 2/32 (6.3%)`, `httpx 0/2`; **`timeouts = 0/80 (0.0%)`**, `empty_patches = 6/80 (7.5%)`, `edit_error_rate = 50.96%` (`133/261`), `mean_s = 111.8s` (`proj_120_h = 3.98h`), `156.8m` wall time |
| `M2-E4B-01` (probe) — E4B v3 TDD + Python fallback Draw 1 (`gemma4_e4b_edge_v3`, `035c3f055edf`, `sandhi-holdout40-e4b-v3` v2) | **MIXED (keep edit fallback, drop `git checkout` revert)** | **Draw 1: `7/40` (`17.5%`)**; **cut `edit_error_rate` `50.96% → 37.96%` (`41/108`, `18` `/tmp/apply_fix.py` uses, `0` `/tmp` `write_file` errors)**, cut pytest `exit_code=2` crashes `7.5% → 2.5%` (`1/40`), doubled `fastapi` `6.3% → 12.5%` (new solve `fastapi_14360`; combined E4B pool now **`12/40 = 30.0%`**); **however**, Stage 2's `git checkout -- .` instruction doubled `empty_patches` (`7.5% → 15.0%`, `6/40`) and slowed mean to `141.2s` (`2/40` timeouts including `requests_7427`, `proj_120_h = 4.96h`, `101.9m` wall time) |

**Closes?** `M0-EVAL-01`, `M0-EVAL-02`, and `M0-EVAL-03` ready for independent `spec-verifier` sign-off; M0 closes once Daily Submission #1 (`M0-SUB-01`) is approved by Pushkar and queued on Kaggle.
**Key M1/M2 diagnostic takeaways:**
- **31B (`M1`):** `skill_calls == 0` across all 80 runs (dead `sandhi-core` skill schema can be dropped in `M1-ABL-01`!), while `13.75%` timeouts (`8m` cap) and `12.5%` empty patches are our highest-ROI M1 levers (`fastapi_12942` solved in d1, timed out in d2).
- **E4B (`M2`):** 2-stage `SequentialAgent` lifted mean from `13.75%` → **`18.75%`** (Pass@2 **`25.0%`**) with `proj_120_h = 3.98h` (3× headroom for `ParallelAgent` Best-of-2 in `M2-E4B-02` after Nov 28 quota reset!), while `edit_error_rate` remains `50.96%` (a surgical Python-assisted edit fallback or line-edit skill could unlock even more!).
