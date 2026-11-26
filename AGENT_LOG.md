# AGENT_LOG

Append-only. **Newest entry at the top.** Never edit past entries — append corrections as new ones.

Every session writes an entry, including failed sessions. `Compute / remote resources` and `Noticed, did not fix` may not be empty without a reason.

---

## 2026-11-26 — Gemini 4 / Antigravity — M0 (`feat/m0-eval-01-holdout-harness`, Linux CI POSIX sort fix)

**Milestone:** M0 — Competition Bootstrap, Validator & Dual-Track Baselines
**Mode:** CI cross-platform determinism fix (`M0-EVAL-01`)
**Tasks attempted:** M0-EVAL-01 (cross-platform Windows/Linux bundle digest parity)
**Landed:**
- Caught a cross-platform `WindowsPath` (case-insensitive) vs `PosixPath` (case-sensitive) sort discrepancy on GitHub Actions Linux CI (`spec-gate` run `45781587053`): `skills/sandhi_core/SKILL.md` sorted after `scripts/` on Windows and before `scripts/` on Linux.
- Fixed `src/sandhi/validator.py` (`_sorted_files`, `compute_bundle_digest`, `pack_submission`) and `src/sandhi/holdout.py` (`_embed_validated_profile`, Cell 3 `_bundle_digest`, `write_kaggle_eval_notebook` LF write) to sort strictly by `p.relative_to(root_dir).as_posix()`.
- Rebuilt `notebooks/sandhi_{sanity3,holdout40}_eval.ipynb` with canonical OS-independent digests (`gemma4_31b_flagship`: `385763ce7286`; `gemma4_e4b_edge`: `7a4fe54a041b`) and verified `15/15` local tests + `spec_lint.py --strict`.
**Did not land:** Live 4×L4 execution (still blocked on `Kaggle/kaggle-cli#1140` + local `KAGGLE_API_TOKEN` for `sandhi push-eval-nb`).
**Compute / remote resources:** Local PC lightweight only (<5s); GitHub Actions CI (`ubuntu-latest`); 0 Codespaces running; `0s` Kaggle GPU spent (30h remaining).
**Blockers:** Upstream `Kaggle/kaggle-cli#1140` — unblocked once `KAGGLE_API_TOKEN` (or `~/.kaggle/access_token`) is configured for `python -m sandhi push-eval-nb`.
**Noticed, did not fix:** None new beyond prior entry (M3 Apache 2.0 attribution check for local-eval sandbox helper; LoRA dataset mount if >50 MB adapters are added in M1/M2).
**Spec changes:** Updated canonical 31B digest in `spec/evals.md` (`385763ce7286`).
**Next action:** Confirm green GitHub Actions Linux CI + final independent `spec-verifier` pass, then hand off exact `sandhi push-eval-nb` unblock command.

---

## 2026-11-26 — Gemini 4 / Antigravity — M0 (`feat/m0-eval-01-holdout-harness`, verifier fixes)

**Milestone:** M0 — Competition Bootstrap, Validator & Dual-Track Baselines
**Mode:** remediation of independent `spec-verifier` findings on `e998de3`
**Tasks attempted:** M0-EVAL-01 (remediation pass)
**Landed:**
- Fixed confirmed High bug in `_inspect_trace` (`src/sandhi/holdout.py`): now collects `obs_by_id` across all ATIF steps and decodes JSON-string `content` payloads directly instead of double-escaping via `json.dumps(obs)` (previously 100% false-negative on tool/edit/skill error counts).
- Hardened live 4×L4 safety & scorer parity: added defensive `install_litellm_reasoning_patch()` hook, added fail-fast 4×L4 VRAM/GPU-count guard for 31B runs (`>=4` GPUs or `>=80 GiB`), moved `server.start()` inside `try/finally`, and added `urllib.error.HTTPError` body surfacing in `push_kaggle_eval_notebook`.
- Closed spec drift & test gaps: updated `spec/architecture.md` capability register (marking Holdout-40 notebook `in progress` until live 4×L4 run), documented Kaggle REST auth paths & `Kaggle/kaggle-cli#1140`, strengthened `G-03`/`G-04`/`N-05` tests (literal `16/16/7/1` counts, `_inspect_trace` ATIF string+dict+cross-step test, `files_b64` binary round-trip, CLI entrypoints, `kaggle.json`/`access_token` auth, `HTTPError`, and committed `.ipynb` sync check), and rebuilt `notebooks/sandhi_{sanity3,holdout40}_eval.ipynb`.
**Did not land:** Live 4×L4 execution still awaits local `KAGGLE_API_TOKEN` / `~/.kaggle/access_token` (or Kaggle UI input attachment) due to `Kaggle/kaggle-cli#1140`.
**Compute / remote resources:** Local PC lightweight only (`pytest` <3s, `spec_lint` <1s); 0 Codespaces running; `0s` Kaggle GPU quota used (30h remaining).
**Blockers:** Same upstream Kaggle MCP bug `Kaggle/kaggle-cli#1140` — unblocked via `KAGGLE_API_TOKEN` + `python -m sandhi push-eval-nb`.
**Noticed, did not fix:** Before M3 public Apache 2.0 release (post-Dec 2), verify Apache 2.0 license/attribution for the scorer-like local sandbox wheel-selection helper pattern in `src/sandhi/holdout.py`. Also base64-embedding `.safetensors` in Cell 3 will need a private Kaggle dataset mount if large (150–450 MB) LoRAs are tested in M1/M2.
**Spec changes:** Updated `spec/architecture.md` (capability status, secrets paths, and REST push workaround note).
**Next action:** Re-verify with independent `spec-verifier`, then stop and hand off exact one-command unblock to push & run 4×L4 `sanity3` and `holdout40`.

---

## 2026-11-26 — Gemini 4 / Antigravity — M0 (`feat/m0-eval-01-holdout-harness`)

**Milestone:** M0 — Competition Bootstrap, Validator & Dual-Track Baselines
**Mode:** implementation + live Kaggle MCP verification (`M0-EVAL-01`)
**Tasks attempted:** M0-EVAL-01 (and preparation for M0-EVAL-02 / M0-EVAL-03)
**Landed:**
- Verified live competition state via Kaggle MCP (`gemma-4-developer-agent` ID `149921`, entered, 6,790 teams, deadline `2026-12-02T23:59:00Z`, Main Public LB #1 = `0.24` 18-way tie, Small Model LB #1 = `0.12` 2-way tie), GitHub repo (`Pushkar0997/sandhi`, private, 0 Codespaces), and `0s` GPU quota used (`30h` remaining before `2026-11-28T00:00:00Z` reset).
- Discovered two critical empirical facts before spending any GPU quota:
  1. Of the 129 public tasks, exactly **114** are doubly-verified sound (empty fails + gold passes in both Docker and Kaggle scorer-like sandbox: `62 fastapi`, `44 rich`, `7 requests`, `1 httpx` — making the earlier `10 httpx` note in `spec/evals.md` impossible). Moreover, plain `sandbox='subprocess'` grades only 52/129 gold patches unless configured with a scorer-like Python 3.13 venv + competition/local-eval wheels + shims (127/129 gold pass, 114/114 sound pass).
  2. Hosted Kaggle MCP `save_notebook` has an open upstream bug (`Kaggle/kaggle-cli#1140`): it silently drops `competitionDataSources`, `datasetDataSources`, `kernelDataSources`, and `modelDataSources` (confirmed via 0-GPU CPU probes on `pushkarkumar0997/sandhi-sanity3-eval` showing `/kaggle/input` empty). The official REST endpoint `POST https://www.kaggle.com/api/v1/kernels/push` attaches all sources cleanly using `KAGGLE_API_TOKEN` or `~/.kaggle/kaggle.json`.
- Implemented `src/sandhi/holdout.py` + `sandhi build-eval-nb` & `sandhi push-eval-nb` in `src/sandhi/cli.py`: canonical 3-task sanity split (`fastapi_11194`, `rich_2725`, `httpx_3672`), canonical stratified Holdout-40 split (`16 fastapi + 16 rich + 7 requests + 1 httpx`, interleaved), pre-embed `sandhi validate` gate, scorer-like Python 3.13 sandbox setup, model-grouped `VllmServer` (`tp=4`) loop with crash-safe incremental CSV/JSON/trace diagnostics in `/kaggle/working/` (keeping venv/raw files in `/tmp/` to avoid Kaggle's 500-file output limit), and stdlib REST push workaround (`enableInternet=False`, `isPrivate=True`, `machineShape=NvidiaL4`).
- Generated validated `notebooks/sandhi_sanity3_eval.ipynb` and `notebooks/sandhi_holdout40_eval.ipynb`, added unit tests `G-03`, `G-04`, `N-04`, `N-05` (`15/15` pytest passed, `spec_lint.py --strict` 0 errors/0 warnings), and QuickSaved full `sandhi_sanity3_eval.ipynb` (v9, `kernel_id=147552516`, `NvidiaL4`, Internet OFF, Private) on Kaggle.
**Did not land:** Live 4×L4 execution of `sanity3` and `Holdout-40` (`M0-EVAL-02` / `M0-EVAL-03`) — blocked cleanly on `Kaggle/kaggle-cli#1140` because no local `KAGGLE_API_TOKEN` / `~/.kaggle/kaggle.json` exists yet for `POST /api/v1/kernels/push`.
**Compute / remote resources:** Local PC lightweight only (`pytest` 2.48s, `spec_lint` <1s, editable install of `sandhi`); 0 Codespaces created/running (`gh cs list` empty); Kaggle CPU probes only (`0s` GPU quota used, `108000s` = 30h GPU / `72000s` = 20h TPU remaining; no running Kaggle sessions).
**Blockers:** Upstream Kaggle MCP bug `Kaggle/kaggle-cli#1140` drops all `*DataSources` on `save_notebook`. Unblock in 1 step: configure standard `KAGGLE_API_TOKEN` (or `~/.kaggle/access_token` / `~/.kaggle/kaggle.json`) and run `python -m sandhi push-eval-nb --slug pushkarkumar0997/sandhi-sanity3-eval --title "Sandhi Sanity3 Eval" --mode sanity3 --draws 1 --profiles submissions/gemma4_31b_flagship submissions/gemma4_e4b_edge` (then monitor/download outputs via Kaggle MCP).
**Noticed, did not fix:** `submissions/gemma4_31b_flagship/` keeps `sandhi_core` skills enabled (`locate.py`, `verify_delta.py`), which still needs live trace inspection in `sanity3` and A/B ablation vs flat 6-tool in `M1-ABL-01`; `build_kaggle_eval_notebook` currently reads `adapters` from the first profile per model (fine now since 0 adapters exist; merge adapters across profiles if comparing base vs LoRA in M1/M2).
**Spec changes:** Updated `spec/evals.md` (corrected Holdout-40 stratification to `16 fastapi + 16 rich + 7 requests + 1 httpx` from the 114 doubly-verified sound pool; added `G-03`, `G-04`, `N-04`, `N-05` and recorded verdict) and `spec/architecture.md` (added `holdout.py`, `notebooks/`, updated capability & claims registers).
**Next action:** Set `KAGGLE_API_TOKEN` (or `~/.kaggle/access_token`), run `sandhi push-eval-nb` for `sanity3` (~20 min on 4×L4), confirm 0 harness/tool errors via Kaggle MCP, then launch 2-draw `holdout40` (`M0-EVAL-02` / `M0-EVAL-03`) before asking human approval for Daily Submission #1 (`M0-SUB-01`).

---

## 2026-11-26 — Gemini 4 Neon / Antigravity — M0

**Milestone:** M0 — Competition Bootstrap, Validator & Dual-Track Baselines
**Mode:** bootstrap (initial repo setup + full competition intelligence capture)
**Tasks attempted:** M0-CORE-01, M0-VAL-01, M0-SKL-01
**Landed:**
- M0-CORE-01 — Captured full competition rules, prizes (\$65k Main + \$10k Small Model Bonus), leaderboard standings (Main #1 = `0.24`, Small Model #1 = `0.12`), official `HARNESS_README.md`, and key forum empirical findings (`761941`, `760014`, `761004`, `745998`, `760471`, `751104`, `748287`) into `docs/COMPETITION_INTEL.md` and `docs/HARNESS_REFERENCE.md`; bootstrapped `spec-driven-development` v3 files, enforcement hooks, and `D:\coding_work\Hackathons\Google_Gemma4_Kaggle_Developer_Agent\README.md`.
- M0-VAL-01 — Implemented offline Kaggle submission validator & packager (`src/sandhi/validator.py`, `src/sandhi/cli.py`) enforcing `INV-1`..`INV-6` with unit tests in `tests/test_validator_and_skills.py`.
- M0-SKL-01 — Built initial Dual-Track profiles (`submissions/gemma4_31b_flagship/` with `sandhi_core` stdlib AST `locate.py` + `verify_delta.py` skill scripts; `submissions/gemma4_e4b_edge/` with calibrated low-think `768` + `8192` output channel) ready for 4×L4 holdout ablation.
**Did not land:** M0-EVAL-01 (Kaggle 4×L4 40-task holdout evaluation notebook — intentionally left as first task for the dedicated project chat).
**Compute / remote resources:** Local PC lightweight only (validation & unit tests < 5s); 0 Codespaces created/running; 0s Kaggle GPU quota spent (30h GPU / 20h TPU remaining before 2026-11-28 reset).
**Blockers:** None.
**Noticed, did not fix:** `submissions/gemma4_31b_flagship/` attaches `sandhi_core` ADK skill scripts, while Topic 760014 warns that extra tool schemas can sometimes increase tool-call errors on smaller models — must A/B test 31B with `sandhi_core` vs pure flat 6-tool baseline on Holdout-40 before submitting (tracked in M1-ABL-01). Also E4B `ParallelAgent` best-of-2 candidate synthesis is not wired yet (tracked in M2-E4B-01).
**Spec changes:** Created full initial spec set (`BRIEF.md`, `CONTRACT.md`, `AGENTS.md`, `spec/*.md`).
**Next action:** Move `D:\coding_work\Artificial_Intelligence\sandhi` into a dedicated Antigravity Local Project and execute `M0-EVAL-01` (build & run 3-task sanity + 40-task holdout evaluation notebook on Kaggle 4×L4 via Kaggle MCP).
