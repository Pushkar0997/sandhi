# architecture.md — Sandhi (सन्धि)

## 1. Stack

| Layer | Choice | Version | Why |
|---|---|---|---|
| Language | Python | `3.13` | Identical to Kaggle `Dockerfile.sandbox` (`ast`, `json`, `zipfile`, `subprocess`) |
| Config / Validation | `PyYAML` | `>=6.0` | Parses ADK `agent.yaml`, `!include` tags, `sampling.yaml`, `eval_config.yaml` |
| Agent Runtime (Competition) | Google ADK (`adk-submission`, `swegemma`) + vLLM | Competition 2026-10 | Closed declarative YAML compiler; runs on 4× NVIDIA L4 (96 GB VRAM) |
| Agent Skills | Zero-dependency Python 3.13 stdlib scripts | `3.13` | Offline Container A (`network_mode="none"`) cannot `pip install` |
| Testing | `pytest` | `>=8.0` | Fast serial local unit tests + Kaggle Phase 2 hermetic test runner |

## 2. Structure

```text
sandhi/
├── src/sandhi/                 ← Reusable product CLI & offline submission validator (Apache 2.0)
│   ├── validator.py            ← Enforces all Kaggle harness constraints before upload
│   ├── holdout.py              ← Deterministic Holdout-40 split, zero-internet 4×L4 notebook builder & Kaggle REST pusher
│   └── cli.py                  ← `sandhi validate`, `sandhi pack`, `sandhi build-eval-nb`, and `sandhi push-eval-nb` entrypoints
├── notebooks/                  ← Generated zero-internet Kaggle 4×L4 offline evaluation notebooks (no data)
├── submissions/                ← Declarative ADK submission profiles (one dir per track/experiment)
│   ├── gemma4_31b_flagship/    ← Track 1 ($65k Main) v0 baseline: 31B model + sandhi-core stdlib skills
│   ├── gemma4_31b_flagship_v2/ ← Track 1 ($65k Main) M1 candidate: flat 6-tool, thinking=2048, /tmp heredocs, 44 calls
│   ├── gemma4_e4b_edge/        ← Track 2 ($10k Bonus) v1 baseline: E4B calibrated low-think
│   ├── gemma4_e4b_edge_v2/     ← Track 2 ($10k Bonus) promoted v2: 2-stage SequentialAgent solver→verifier
│   ├── gemma4_e4b_edge_v3/     ← Track 2 ($10k Bonus) v3 ablation: TDD repro-first + Python-fallback editor
│   └── gemma4_e4b_edge_v4/     ← Track 2 ($10k Bonus) v4 hybrid: v2 speed + v3 Python fallback + non-destructive backup
├── docs/                       ← Competition intelligence & official HARNESS_REFERENCE.md
├── spec/                       ← Spec-driven development v3 truth documents
├── scripts/                    ← Portable enforcement (`spec_lint.py`, `spec-gate.sh`, `protect-contract.sh`)
└── tests/                      ← Fast (<5s) local unit tests tagged with eval IDs
```

Rule: `submissions/*` must stay self-contained and strictly declarative (only permitted Kaggle extensions) so `sandhi pack` zips a directory directly with zero post-processing surprises.

## 3. Data model

- **Submission Bundle:** Directory rooted at `agent.yaml`, optional `eval_config.yaml`, `configs/*.yaml`, `prompts/*.md`, `sub_agents/*.yaml`, `skills/<name>/{SKILL.md,scripts/*.py,resources/*.md}`, and optional `adapters/<name>/{adapter_config.json,adapter_model.safetensors}`.
- **Validation Report:** Structured list of `ValidationIssue(severity="ERROR"|"WARNING", code, path, message)` plus resolved model set, total unpacked bytes, and deterministic SHA-256 bundle digest.
- **Holdout Run Record:** JSON summary of `config_name`, `model`, `bundle_digest`, `draw_id`, `resolved_count`, `total_tasks`, `empty_patches`, `timeouts`, `avg_seconds`, and per-repo breakdown.

## 4. Capability register

**Consult before building anything. Never build on an unsupported capability.**

| Capability | Status | Needed for |
|---|---|---|
| Offline Kaggle submission schema validation (`sandhi validate`) | supported | M0 — zero wasted daily submissions |
| Deterministic submission zip packaging + SHA-256 digest (`sandhi pack`) | supported | M0 — reproducible submissions & variance tracking |
| Stdlib AST symbol/caller/test locator (`locate.py`, handles `async def`) | supported | M0/M1 — fast localization without graph-tool failures |
| Stdlib syntax + protected-file + patch hygiene verifier (`verify_delta.py`) | supported | M0/M1 — eliminate syntax errors & workspace leaks |
| Kaggle 4×L4 Holdout-40 automated evaluation notebook | supported (verified across 249 live 4×L4 runs with 0 harness crashes) | M0/M1 — statistical A/B ablation before LB submits |
| 2-stage `SequentialAgent` solver→verifier (`gemma4_e4b_edge_v2`) | supported (promoted +2.0 tasks mean on Holdout-40) | M2 — Track 2 Small Model uplift |
| Multi-candidate `ParallelAgent` Best-of-N synthesis + selector | **not supported** | M1/M2 — unlocking Pass@k -> Pass@1 uplift |
| Local Ollama/vLLM runtime adapter (`sandhi run <local-repo>`) | **not supported** | M3 (post-Dec 2) — standalone commercial developer CLI |
| Verified rejection-sampled LoRA adapter pipeline | **not supported** | M2 (conditional only if base+harness plateaus) |

## 5. Scale assumptions

- Competition evaluation: ~120 hidden test tasks (60 public / 60 private) within a 12-hour total wall-clock cap (<= 6 min average per task; per-task cap 6–9 min).
- Submission archive: `< 3 GiB` unpacked (`< 100 KB` for prompt+skill configs; `~150–450 MB` per rank-16/32 LoRA if used).
- Post-competition product: Local repos up to 50,000 Python files (AST scan scoped to target package/git-tracked `.py` files under 2 seconds).

## 6. Performance budget

- Local `python scripts/spec_lint.py --strict` + `pytest -n 0 tests/`: **< 5 seconds**, **< 200 MB RAM**.
- Skill script `locate.py` inside Container A (2 vCPU, 4 GiB RAM): **< 1.5 seconds**, stdout **<= 4,500 chars**.
- Skill script `verify_delta.py` inside Container A: **< 2.0 seconds** (excluding optional targeted pytest), stdout **<= 4,500 chars**.
- Per-task agent runtime on Kaggle 4×L4: average **<= 4.5 minutes** so 120 hidden tasks finish comfortably under 12 hours (~9h target including setup).

## 7. Security and privacy

- Stored about users: none.
- Never logged: `KAGGLE_API_TOKEN`, `GITHUB_PAT`, `.env`, any credential header.
- Secrets: Stored strictly outside this repo (`~/.gemini/config/mcp_config.json`, optional local Kaggle REST auth via `KAGGLE_API_TOKEN` env / `~/.kaggle/access_token` / `~/.kaggle/kaggle.json`, and Windows Keyring for `gh`); competition data is gitignored and never redistributed.

## 8. Architecture claims register

| Claim | Status | Evidence |
|---|---|---|
| Offline validator enforces single-model, extensions, size, `!include`, `{hints?}`, and token ceilings | honored | `tests/test_validator_and_skills.py::test_INV1_validator_rules` & `test_INV2_prompt_and_termination_hygiene` |
| `locate.py` resolves `def`, `async def`, classes, callers, and candidate tests using Python stdlib only | honored | `tests/test_validator_and_skills.py::test_INV3_locate_handles_async_and_stdlib` |
| `verify_delta.py` detects syntax errors, protected-file edits, and untracked workspace clutter | honored | `tests/test_validator_and_skills.py::test_G01_verify_delta_hygiene` |
| Holdout-40 notebook generator validates embedded bundles, enforces internet OFF + private notebook, and stratifies 40 doubly-verified sound tasks | honored | `tests/test_validator_and_skills.py::test_G03_holdout_split_and_notebook_builder`, `test_G04_kaggle_rest_push_payload_and_dry_run`, `test_N04_notebook_builder_rejects_invalid_bundle`, `test_N05_kaggle_rest_push_rejects_missing_creds_and_invalid_sources` |
| Dual-track profiles (31B Flagship + E4B Edge) beat Public LB #1 (`0.24` / `0.12`) | conceptual | Pending M1/M2 Kaggle 4×L4 Holdout-40 and LB verification |
| Local Ollama/vLLM runtime CLI (`sandhi run`) works on arbitrary developer repos | conceptual | Deferred to M3 (post-competition productization) |

## 9. Compute & resource topology

- **Local host envelope:** 7.77 GB RAM (8 GB), Intel Core i3-1005G1 (2 cores / 4 threads), no discrete GPU, Windows.
- **Never run locally:** vLLM serving, Docker SWE-bench containers, full dataset/snapshot extraction, LoRA training, local LLMs, parallel pytest workers.
- **CI runner:** GitHub Actions `ubuntu-latest` (`.github/workflows/spec-gate.yml`) running `bash scripts/spec-gate.sh ci` (`spec_lint --strict` + full unit tests).
- **On-demand Linux CPU / Docker:** GitHub Codespaces (`standardLinux32gb`, 4 cores / 16 GB RAM, 180 core-hrs/month Student Pack) via `gh cs` — mandatory `gh cs stop` teardown immediately after any job.
- **GPU evaluation & training:** Kaggle 4×L4 interactive/batch notebooks (`96 GB` VRAM, `machineShape="NvidiaL4"`, internet disabled, 2× quota burn = 15 real 4×L4 hrs before Nov 28 reset + 15 real hrs Nov 28–Dec 2). Due to upstream `Kaggle/kaggle-cli#1140` (hosted MCP `save_notebook` silently drops `*DataSources`), push notebooks via `sandhi push-eval-nb` (`POST /api/v1/kernels/push`) and monitor/download results via Kaggle MCP.
- **Teardown & quota invariant:** Check `get_accelerator_quota` and `gh cs list` before launching heavy jobs; cancel broken Kaggle sessions and stop Codespaces immediately; record all usage in `AGENT_LOG.md` and `BRIEF.md`.
