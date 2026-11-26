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

### 2026-11-26 — M0-EVAL-01/03 live 4×L4 Holdout-40 E4B baseline & E4B v2 launch

| Criterion | Verdict | Evidence |
|---|---|---|
| Local spec lint, 15 unit tests (`INV-1..6`, `G-01..04`, `N-01..05`), dual-track validate/pack | PASS | `spec_lint.py --strict` (0 errors, 0 warnings), `pytest tests/ -v` (15 passed), GitHub Actions Linux CI `spec-gate` green; 31B (`0657e72e2feb`), E4B v1 (`7a4fe54a041b`), E4B v2 (`459798db7d0c`) |
| Live 4×L4 `sanity3` (`gemma4_31b_flagship`, `0657e72e2feb`, `sandhi-sanity3-eval` v12) | PASS | `2/3` solved (**66.7%**: `fastapi_11194` `True` 299.5s, `rich_2725` `True` 223.8s, `httpx_3672` `False` 290.9s), `0` harness errors, `0` empty patches, `0` timeouts, `0/14` edit errors (`0.0%`), `271.4s/task` avg (`proj_120_h = 9.3h`) |
| Live 4×L4 **2-draw Holdout-40 baseline** (`gemma4_e4b_edge`, `7a4fe54a041b`, `sandhi-holdout40-e4b` v2, `M0-EVAL-03`) | **PASS (recorded)** | **Draw 1: `6/40` (`15.0%`), Draw 2: `5/40` (`12.5%`), Mean: `5.5 ± 0.5 / 40` (`13.75%`), Pass@2 union: `8/40` (`20.0%`)**; per-repo: `requests 6/14 (42.9%)`, `rich 3/32 (9.4%)`, `fastapi 2/32 (6.3%)`, `httpx 0/2`; `0/80` harness crashes, `5/80` empty (`6.25%`), `1/80` timeout (`1.25%`), `mean_s = 81.9s` (`proj_120_h = 2.98h`), `edit_error_rate = 51.97%` (`132/254`), `116.3m` wall time |
| Live 4×L4 `sanity3` (`gemma4_e4b_edge_v2`, `4116568d40dd`, `sandhi-sanity3-eval` v13) | PASS | `1/3` solved (**33.3%**: `rich_2725` `True` 152.5s), `0` harness errors, `0` empty patches, `0` timeouts, `proj_120_h = 5.81h`; refined to `459798db7d0c` (`max_tool_calls: 44`, Stage 1 <=22 calls, single-file `pytest`, duplicate-edit guard) |
| Live 4×L4 2-draw Holdout-40 (`M0-EVAL-02` 31B & `M2-E4B-01` E4B v2) | RUNNING | `pushkarkumar0997/sandhi-holdout40-31b` v2 (`147570354`, `0657e72e2feb`, ~4.4h elapsed) & `pushkarkumar0997/sandhi-holdout40-e4b-v2` v2 (`147616373`, `459798db7d0c`, passed 3.5m startup check, ETA ~23:00 IST) |

**Closes?** Not yet — `M0-EVAL-01` and `M0-EVAL-03` have full live 4×L4 evidence; awaiting `M0-EVAL-02` (31B Holdout-40) and `M2-E4B-01` (E4B v2 Holdout-40) completion + independent `spec-verifier` review before ticking checkboxes and requesting human approval for Kaggle LB submission (`M0-SUB-01`).
**Caveats carried forward:** On E4B v1 Holdout-40, `51.97%` of `edit_file` calls failed (`119/132` `old_string not found`) and `71.2%` of runs skipped `pytest`; E4B v2 (`SequentialAgent` Solver → Fresh-Context Verifier) directly tests fixing both. On 31B `sanity3` v12, `skill_calls == 0` — inspect full 31B Holdout-40 traces for `M1-ABL-01`.
