# AGENTS.md — Sandhi (सन्धि)

**Read this completely before touching any code.**

**Rigor level:** `spec-anchored` (6-day competition sprint calibrated) — see `spec-driven-development` v3 skill.

---

## 1. Read order

1. `AGENTS.md` — this file
2. `CONTRACT.md` — competition & product invariants (outranks everything)
3. `docs/COMPETITION_INTEL.md` — live leaderboard, rules, 4×L4 budget, empirical findings
4. `spec/architecture.md` — stack, capabilities, compute topology
5. `spec/plan.md` & `spec/tasks.md` — active milestone & backlog
6. `AGENT_LOG.md` — top 3 entries (current state & active remote compute)

Consult `docs/HARNESS_REFERENCE.md` whenever modifying YAML schemas, ADK tools, skills, LoRA adapters, or `eval_config.yaml`. Read `spec/evals.md` and `spec/smoke.md` before every Kaggle submission.

**You do not verify your own work.** Spawn an independent read-only `spec-verifier` subagent (or fresh session using `.claude/agents/spec-verifier.md`) before ticking task checkboxes or recording milestone verdicts.

**If a task conflicts with `CONTRACT.md`, the contract wins.** Stop and flag it.

---

## 2. Hard invariants

Never break these without explicit human approval:

### INV-1 — Strict Kaggle submission schema & single-model compliance
Every submission bundle must pass `python -m sandhi validate` (single allowed base model, valid extensions, `< 3 GiB`, resolved `!include`, `<= 32768` context limits).

### INV-2 — Safe ADK state templating & clean patch hygiene
Always `{hints?}`, never bare `{hints}`; only the last agent in a `SequentialAgent` holds `submit_patch`; scratch scripts go in `/tmp`; never edit protected test/config files.

### INV-3 — Privacy, zero cost, and Apache 2.0 compliance
Repo stays private until after `2026-12-02T23:59:00Z`; \$0 extra spend; no competition data or secrets in git; all code/deps Apache 2.0 / OSI permissive-compatible.

---

## 3. Stack — pinned

| Layer | Choice | Version |
|---|---|---|
| Language | Python | `3.13` (matches Kaggle `Dockerfile.sandbox`) |
| Agent Config | Google ADK Declarative YAML (`adk-submission` / `swegemma`) | Competition harness 2026-10 |
| Serving (Kaggle) | vLLM OpenAI-compatible `/v1` on 4× NVIDIA L4 (96 GB VRAM) | Competition image (`max_model_len=32768`) |
| CLI / Validator | `sandhi` (Python stdlib + `PyYAML>=6.0`) | `0.1.0` |
| Testing | `pytest` (serial locally) + Kaggle 4×L4 holdout harness | `pytest>=8.0` |

Do not add heavy dependencies to `src/sandhi` or ANY third-party dependency to `submissions/*/skills/*/scripts/*.py` (Container A is offline).

---

## 4. Autonomy & approval boundaries

### Autonomous zone (execute without pausing)
- Implement approved stories/tasks inside a feature branch or isolated git worktree (one atomic commit per task)
- Develop and unit-test `src/sandhi/` validator/CLI, deterministic stdlib skill scripts (`locate.py`, `verify_delta.py`), and declarative YAML submission profiles
- Run local fast checks (`python scripts/spec_lint.py`, `pytest tests/`, `python -m sandhi validate ...`)
- Push/monitor offline evaluation notebooks on Kaggle 4×L4 via Kaggle MCP **within the weekly quota budget** (always check `get_accelerator_quota` first and disable internet on 4×L4 notebooks!)
- Spawn read-only research or `spec-verifier` subagents, fix `PARTIAL`/`FAIL` findings, and update `AGENT_LOG.md` + `BRIEF.md`
- Dispatch Linux CPU checks to GitHub Actions CI or a GitHub Codespace (`gh cs ssh` followed immediately by `gh cs stop`)

### Checkpoint / stop-and-ask zone (hard human gate)
- **Making a Kaggle competition leaderboard submission** (max 1/day, 20–24h queue — always present holdout evidence + `sandhi validate` output and get explicit go-ahead!)
- Selecting or changing the 2 Final Submissions on Kaggle
- Editing `CONTRACT.md` or weakening any invariant/eval
- Merging to `main`, making the GitHub repo public, or incurring any monetary cost
- Destructive operations (`delete_repo`, `git push --force`, `--no-verify`)
- **2 consecutive failures** on the same task or holdout regression — stop, diagnose, rewrite spec/hypothesis

---

## 5. Execution environment & resource constraints

**Local hardware envelope:** `7.77 GB RAM (8 GB)`, Intel Core i3-1005G1 (`2 cores / 4 threads`), integrated Intel UHD GPU (no discrete GPU), Windows.

**Control-plane rule:** Treat the local Windows PC strictly as a lightweight control plane.
- **Allowed locally:** spec/code/prompt edits, git, `python scripts/spec_lint.py`, `pytest tests/` (< 5s, < 200 MB RAM), `python -m sandhi validate/pack`, Kaggle MCP calls, `gh` CLI orchestration.
- **Forbidden locally:** vLLM inference, Docker sandbox containers, full SWE-bench evaluation runs, downloading multi-GB snapshots/embeddings, LoRA fine-tuning, local LLMs, parallel test workers (`-n auto`), multiple heavy background servers.
- **Mandatory local caps:** serial pytest (never `-n auto`), `pip install --no-cache-dir`, single-threaded commands only; keep `SPEC_OFFLOAD_FULL_TESTS=1` if full tests ever grow heavy.

### Compute routing table

| Workload | Executor | Quota / guardrail |
|---|---|---|
| Edits, git, `spec_lint.py`, unit tests, `sandhi validate/pack`, MCP orchestration | **Local PC (Windows)** | Serial only; < 15s, < 500 MB RAM |
| Strict spec lint + full Python test suite on Linux | **GitHub Actions CI** (`spec-gate.yml`) | Free Linux runner on every push/PR |
| Linux shell testing, Docker build checks, heavy Python AST benchmarks | **GitHub Codespaces** (`standardLinux32gb`, 4C/16GB RAM via `gh cs`) | 180 core-hrs/mo Student Pack — **ALWAYS run `gh cs stop` immediately after batch job** |
| Offline 40-task SWE-bench holdout evals (31B & E4B) + optional LoRA probes | **Kaggle 4×L4 Notebooks (via Kaggle MCP)** | 30h GPU/wk = **15 real 4×L4 hrs/wk** (2× burn rate); resets `2026-11-28 00:00 UTC` → 30 real 4×L4 hrs across sprint! **MUST have internet DISABLED on L4×4; check `get_accelerator_quota` first; cancel broken runs immediately!** |
| Long unattended repo refactors | **Antigravity Remote VM** (optional) | Zero local RAM; remember local `mcp_config.json` isn't auto-mounted |

**Teardown rule:** Never end a session with an ephemeral Codespace running (`gh cs list` must show `Shutdown` or none) or a broken Kaggle 4×L4 notebook spinning (`cancel_notebook_session`). Log exact compute used and teardown confirmation in `AGENT_LOG.md` and `BRIEF.md`.

---

## 6. Working rules

- **One task per commit:** `<type>(<scope>): <task-id> <summary>`. Author commits as **Pushkar Kumar only** (never add AI `Co-Authored-By:` or AI tool mentions in commit messages).
- **Report what you changed:** files created/modified, compute used & torn down, holdout/test evidence, spec files updated, and anything noticed but not fixed.
- **Update the spec in the same commit** if architecture, capabilities, or constraints diverge.
- **Never write a real secret into any tracked file.** Kaggle tokens live only in `~/.gemini/config/mcp_config.json` (and other local agent configs); GitHub auth lives in Windows Keyring (`gh auth`).

---

## 7. Definition of done

- [ ] `python scripts/spec_lint.py --strict` passes with 0 errors and 0 warnings
- [ ] `pytest tests/` passes cleanly and tests carry eval IDs (`INV-*-T`, `G-*`, `N-*`)
- [ ] Both submission profiles pass `python -m sandhi validate`
- [ ] Verified by independent `spec-verifier` (never self-graded)
- [ ] For any submission candidate: 2-draw 40-task 4×L4 holdout results logged in `spec/evals.md` and `spec/smoke.md` checked
- [ ] All ephemeral remote compute (Codespaces, Kaggle GPU runs) stopped/verified clean
- [ ] `AGENT_LOG.md` updated (including `Compute / remote resources`) and `BRIEF.md` refreshed (<= 80 lines)
- [ ] Committed cleanly as `<type>(<scope>): <task-id> <summary>`

---

## 8. Vocabulary & metered-dependency budget

- **Track 1 (Flagship):** `gemma-4-31b-it-qat-w4a16-ct` submission targeting the \$65k Main Prize (`submissions/gemma4_31b_flagship/`).
- **Track 2 (Edge / Small Model):** `gemma-4-e4b-it-qat-w4a16-ct` submission targeting the \$10k Small Model Bonus Prize (`submissions/gemma4_e4b_edge/`).
- **Holdout-40:** Fixed 40-task deterministic subset of the 129 public tasks (stratified across `fastapi`, `rich`, `requests`, `httpx`, keeping `rich` tasks as unseen-repo proxy) evaluated across 2 draws.
- **Budget clause:** Kaggle 4×L4 GPU quota burns at 2× rate (15 real hours before Nov 28 reset + 15 real hours Nov 28–Dec 2). Always dry-run new configs on **3–5 sanity tasks first (~15 min)** before launching a 40-task holdout run (~2–3h). Never probe broken configs on 40 tasks. Daily LB submissions are strictly capped at **1 per day** (~5–6 remaining total).
