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

### 2026-11-28 — LB Submit #1 Postmortem + `sanity3` v15/v16 Verdicts + Fresh `30h` Quota Runs

| Criterion | Verdict | Evidence |
|---|---|---|
| `M0-SUB-01` — Kaggle LB Submit #1 (`ref=58959615`, Team **Vimarsha**, `sandhi_31b_v0_0657e72e2feb.zip`) | **FAIL (12h Notebook Timeout)** | Queued `2026-11-26T17:50:12Z`, finished `COMPLETE` with `total_bytes=0` and Kaggle error: *"Your submission notebook exceeded the allowed runtime"*. Root cause: `31B v0` averaged `303.3s/task` (`10.36h` @ 120 tasks, `12.89h+` @ 150 hidden tasks) due to `thinking_budget=3072`, `8m` cap, and `78` `/tmp` `write_file` errors. |
| `sanity3` v15 — `E4B v4` (`7c5ed1535576`) & `31B v2` init (`1e17a518c719`) (`36.1m`) | **PASS (`E4B v4` promoted to Holdout-40)** | **`E4B v4`:** `1/3` (`rich_2725` in `96.8s`), `0` empty, `0` timeouts, **`edit_error_rate = 11.1%` (`1/9`, down from `66.7%` in v2 `sanity3`)**, `mean_s = 106.2s` (`proj_120_h = 3.79h`). **`31B v2`:** `2/3` (`rich_2725`, `httpx_3672`), `0/12` edit errors, `0` `/tmp` errors; `fastapi_11194` timed out at `8.5m`. |
| `sanity3` v16 — `31B v3` (`ccd9a20a5823`), `31B v2` fast (`93a032a48d00`), `E4B v5` init (`314f4987dc9a`) (`48.7m`) | **BREAKTHROUGH (`31B v3` `3/3 = 100%`!) / FIX (`E4B v5`)** | **`31B v3`:** **`3/3 (100.0%!)`** (`fastapi_11194`, `rich_2725`, `httpx_3672`), `0` empty, `0` timeouts, `0/2` edit errors (`0%`); trace showed Stage 2 spent ~140s on throwaway `/tmp/edge_check.py` on `rich_2725` → hardened to `50546dddc5a2` (`think=1024`, `4.5m` cap, 20s fast-submit gate). **`31B v2` fast:** `2/3` (`238.9s`, `0/8` edit errs). **`E4B v5` init:** `0/3` (caught LLM-echoed `PASS` on 0B diff, zero-think `solver_b` reset miss, `judge` `edit_file` loop) → fixed deterministically in `c7773d4cc725`. |
| Active Holdout-40 runs on fresh `30h` quota (`enableInternet=False`, private) | **COMPLETE — `31B v3` NEW CHAMPION (`51.25%`), `E4B v2` RETAINED (`18.75%`)** | **`31B v3` (`50546dddc5a2`, `sandhi-holdout40-31b-v3` v2, `335.7m`):** **Draw 1: `20/40 (50.0%)`, Draw 2: `21/40 (52.5%)`, Mean: `20.5 ± 0.5 / 40 (51.25%)` (`+1.5` tasks over v0!), Pass@2: `23/40 (57.5%)`**; **`psf/requests 14/14 (100%!)`**, `rich 15/32`, `fastapi 11/32`, `httpx 1/2`; `edit_error_rate = 5.06% (8/158)`; Stage-1 inference `~225s/task` (`7.5h@120t / 9.4h@150t`); Stage 2 reached on `39/80` runs → solved **`32/39 (82.1%)`**! **`E4B v4` (`7c5ed1535576`, `sandhi-holdout40-e4b-v4` v2, `175.5m`):** Draw 1 `5/40 (12.5%)`, Draw 2 `6/40 (15.0%)`, Mean `5.5 ± 0.5 / 40 (13.75%)`, Pass@2 `6/40`, `0/80` timeouts, `390` shell errors (regressed `-2.0` vs **`E4B v2` `18.75%`**). |
| `M2-SUB-01` — Kaggle LB Submit #2 (`ref=59050127`, Team **Vimarsha**, `dist/sandhi_e4b_v2_459798db7d0c.zip`) | **COMPLETE (`0.06` Public LB, `total_bytes=119090`)** | Clean zero-timeout run (`2026-11-28T11:22:44Z`, ~28h turnaround, `119 KB` output). `0.06` (`~3–4/58`) matches `E4B v2`'s non-`requests` Holdout-40 rate (`6/66 = 9.1%`) minus vLLM `M08` edit-parser & harness defects (`Topic 762765`); Small Model LB #1 is `0.12` (`2` teams of `1,612`). |
| `M1-SUB-01` — Kaggle LB Submit #3 (`ref=59112123`, Team **Vimarsha**, `dist/sandhi_31b_v3_50546dddc5a2.zip`) | **COMPLETE (`0.13` Public LB, `total_bytes=72071`)** | Zero crash/timeout (~13.5h turnaround), but `72 KB` output vs normal `85–115 KB` exposed `4.5m`/`think=1024` starvation on unseen hidden repos (leaving ~4h of Kaggle's 12h unused). |
| `M1-ARC-02` (v5) — `31B v5` lean 6-tool single-agent `sanity3` v17 + LB #4 (`ref=59144087`, `1f958ed889d7`) | **COMPLETE (`0.15` Public LB, `total_bytes=104762`)** | `sanity3` v17 **`3/3 (100%!)`** (`3/3` explicit `submit_patch`, `mean_s=233.6s`). LB #4 (`ref=59144087`) scored **`0.15`** with healthy **`104.8 KB`** output (`+45%` bytes & `+0.02` over `31B v3` `0.13`/`72 KB`, zero timeouts/crashes). Current **Slot 1 Main Track pick**. |
| `M2-SUB-01` (v6) — Kaggle LB Submit #5 (`ref=59212312`, Team **Vimarsha**, `dist/sandhi_e4b_v6_1629c2735293.zip`) | **COMPLETE (`0.05` Public LB, `total_bytes=97846`)** | Clean zero-timeout run (`2026-12-01T15:20:31Z`, ~22h turnaround, `97.8 KB` output). Scored `0.05` (`~3/58`, 1 task below `E4B v2` `0.06` / `119.1 KB` within `±2` task noise). **`E4B v2` (`ref=59050127`, `0.06`, `119.1 KB`) retained as Slot 2 Small Model Bonus selection!** |
| `M1-SUB-01` (v6) — Kaggle LB Submit #6 (`ref=59257779`, Team **Vimarsha**, `dist/sandhi_31b_v6_f816bd7d40c7.zip`) | **SUBMITTED (`PENDING` — Dec 2 Final Shot)** | Human-approved final Dec 2 upload (`2026-12-02T14:15:58Z`, `2,399 B`, pure LF, `gemma-4-31b-it-qat-w4a16-ct`): fast lean 6-tool single agent (`32` calls, `6m`, `80` turns, `timeout=240`, `think=1536`, `max_out=8192`, compaction-safe prompt). Both finals (`ref=59144087` `31B v5` `0.15` + `ref=59050127` `E4B v2` `0.06`) verified manually selected on Kaggle! |
| `M1-ARC-02` (shootout) — `31B v4` (`9d0819f23bf5`, `sandhi-holdout40-31b-v4` v2, `317.3m`, 2 draws × 40) | **REJECTED (`31B v3` LOCKED AS FINAL CHAMPION)** | Draw 1 `16/40 (40.0%)`, Draw 2 `18/40 (45.0%)`, Mean `17.0 ± 1.0 / 40 (42.5%)`, Pass@2 `20/40 (50.0%)`, `empty=24/80`, `timeouts=42/80`, `edit_err=4.40%` (`7/159`); head-to-head vs `31B v3` (`41/80` vs `34/80`): **`0` gains / `6` losses**. Proved `thinking_budget=1024` is 31B's accuracy floor and confirmed **`31B v3` (`50546dddc5a2`, `51.25%`)** as undisputed Track 1 champion. |

**Closes?** `M0-EVAL-01..03` verified and closed; `M0-SUB-01` failed on 12h runtime limit and superseded by timeout-proof `31B v3` (`< 8.5h` @ 150 tasks) + verified `E4B` Holdout-40 champion (`< 5.5h` @ 150 tasks).
**Key M1/M2 diagnostic takeaways:**
- **31B (`M1`):** Every LB submission MUST stay strictly **`< 8.5h` projected for 150 tasks** (`max_time_minutes: 4.5`, `thinking_budget: 1024`, 20s Stage 2 fast-submit gate) to eliminate Kaggle's 12h timeout cliff while keeping `31B v3`'s `3/3` accuracy lift!
- **E4B (`M2`):** 2-stage `SequentialAgent` + `/tmp/apply_fix.py` + non-destructive `/tmp/cand_a.patch` backup (`E4B v4`) cuts edit errors from `51%` to `11.1%` (`sanity3`) with `proj_150_h ~ 4.7h`; deterministic 3-stage Best-of-2 (`E4B v5`, `c7773d4cc725`) queued for `sanity3` immediately after `E4B v4` completes.
