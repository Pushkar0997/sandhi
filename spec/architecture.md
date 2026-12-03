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
│   ├── gemma4_31b_flagship/    ← Track 1 ($65k Main) v0 baseline: 31B model + sandhi-core stdlib skills (47.5% H40; timed out on LB >12h)
│   ├── gemma4_31b_flagship_v2/ ← Track 1 ($65k Main) fast flat 6-tool: think=1280, 4.5m cap, 34 calls, /tmp heredocs (2/3 sanity3)
│   ├── gemma4_31b_flagship_v3/ ← Track 1 ($65k Main) 2-stage SequentialAgent: Solver (think=1024) -> 20s Fast-Submit Auditor (51.25% H40, 14/14 requests!)
│   ├── gemma4_31b_flagship_v4/ ← Track 1 ($65k Main) anti-paralysis 2-stage: Solver (think=768, max 1 pre-edit repro, edit <= Call 8) -> Fast-Submit Auditor, 4.3m cap
│   ├── gemma4_31b_flagship_v5/ ← Track 1 ($65k Main) lean 6-tool single-agent: 28 calls, 6.5m cap, 36 turns, think=2560, max_out=8192 (3/3 sanity3, LB 0.15 SELECTED!)
│   ├── gemma4_31b_flagship_v6/ ← Track 1 ($65k Main) fast compaction-safe 6-tool: 32 calls, 6m cap, 80 turns, timeout=240, think=1536 (LB ref=59257779)
│   ├── gemma4_e4b_edge/        ← Track 2 ($10k Bonus) v1 baseline: E4B calibrated low-think (13.75% H40)
│   ├── gemma4_e4b_edge_v2/     ← Track 2 ($10k Bonus) promoted v2: 2-stage SequentialAgent solver->verifier (18.75% H40, 0 timeouts)
│   ├── gemma4_e4b_edge_v3/     ← Track 2 ($10k Bonus) v3 ablation: TDD repro-first + /tmp/apply_fix.py fallback (38% edit err)
│   ├── gemma4_e4b_edge_v4/     ← Track 2 ($10k Bonus) v4 hybrid: v2 speed + v3 Python fallback + /tmp/cand_a.patch backup (11.1% edit err sanity3)
│   ├── gemma4_e4b_edge_v5/     ← Track 2 ($10k Bonus) v5 conditional Best-of-2 Synthesis: Solver A -> Solver B -> Deterministic Judge
│   └── gemma4_e4b_edge_v6/     ← Track 2 ($10k Bonus) v6 lean 6-tool single agent: 36 calls, 6m cap, 44 turns, think=512, max_out=8192 (LB ref=59212312)
├── EXPERIMENTS.md              ← Complete experiment scoreboard, architecture evolution & mistake/fix postmortem ledger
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
| 2-stage `SequentialAgent` fresh-context solver→verifier/auditor (`E4B v2/v4`, `31B v3`) | supported (E4B v2 `+2.0` tasks H40; 31B v3 `3/3` sanity3) | M1/M2 — Eliminating ADK compaction drift & raising accuracy |
| Conditional Sequential Best-of-2 synthesis + `/tmp/cand_*.patch` judge (`E4B v5`) | **unrun / superseded** (replaces unsafe `ParallelAgent`; unrun after quota focused on 31B) | M2 — Explored Pass@2 -> Pass@1 uplift |
| Concurrent `ParallelAgent` editing in shared Container A `/workspace` | **rejected** (filesystem race hazard; use sequential `/tmp/cand_*.patch` instead) | — |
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
- Per-task agent runtime on Kaggle 4×L4: average **<= 3.2 minutes** (`max_time_minutes <= 4.5` on 31B) so even a 150-task hidden split finishes comfortably under the 12-hour global ceiling (`< 8.5h` target including vLLM/sandbox setup).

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
| Dual-track profiles (31B Flagship + E4B Edge) execute cleanly within 12h ceiling and lock both Private LB slots | honored | `31B v5` `0.15` Pub / `0.13` Priv (`ref=59144087`, Slot 1); `E4B v2` `0.06` Pub / `0.06` Priv (`ref=59050127`, Slot 2); did not beat Public `0.24`/`0.12` |
| Local Ollama/vLLM runtime CLI (`sandhi run`) works on arbitrary developer repos | conceptual | Deferred to M3 (post-competition productization) |

## 9. Compute & resource topology

- **Local host envelope:** 7.77 GB RAM (8 GB), Intel Core i3-1005G1 (2 cores / 4 threads), no discrete GPU, Windows.
- **Never run locally:** vLLM serving, Docker SWE-bench containers, full dataset/snapshot extraction, LoRA training, local LLMs, parallel pytest workers.
- **CI runner:** GitHub Actions `ubuntu-latest` (`.github/workflows/spec-gate.yml`) running `bash scripts/spec-gate.sh ci` (`spec_lint --strict` + full unit tests).
- **On-demand Linux CPU / Docker:** GitHub Codespaces (`standardLinux32gb`, 4 cores / 16 GB RAM, 180 core-hrs/month Student Pack) via `gh cs` — mandatory `gh cs stop` teardown immediately after any job.
- **GPU evaluation & training:** Kaggle 4×L4 interactive/batch notebooks (`96 GB` VRAM, `machineShape="NvidiaL4"`, internet disabled, 2× quota burn = 15 real 4×L4 hrs before Nov 28 reset + 15 real hrs Nov 28–Dec 2). Due to upstream `Kaggle/kaggle-cli#1140` (hosted MCP `save_notebook` silently drops `*DataSources`), push notebooks via `sandhi push-eval-nb` (`POST /api/v1/kernels/push`) and monitor/download results via Kaggle MCP.
- **Teardown & quota invariant:** Check `get_accelerator_quota` and `gh cs list` before launching heavy jobs; cancel broken Kaggle sessions and stop Codespaces immediately; record all usage in `AGENT_LOG.md` and `BRIEF.md`.
