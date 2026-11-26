# Competition Intelligence — Google: The Gemma 4 Developer Agent Competition

*Captured live via Kaggle MCP on `2026-11-26` (6 days before final deadline).*

---

## 1. Key Facts, Prizes & Deadlines

- **Competition:** `gemma-4-developer-agent` (ID `149921`) — Host: **Google DeepMind**
- **Entry Status:** **Entered** (`@pushkarkumar0997`) — entry deadline (`2026-11-25`) passed safely!
- **Final Submission Deadline:** **`2026-12-02 23:59:00 UTC`** (**6 days remaining**)
- **License (Winners):** Open Source **Apache 2.0** (commercial use permitted)
- **Active Prize Pools (\$75,000 live):**
  - **Main Track (\$65,000):** 1st **\$37,000** · 2nd **\$18,000** · 3rd **\$10,000**
  - **Small Model Bonus (\$10,000):** Highest Private LB score using `gemma-4-e4b-it-qat-w4a16-ct` or `gemma-4-e2b-it-qat-w4a16-ct` (must be 1 of your **2 selected final submissions**; cross-track eligible!)
  - *(Paper Track \$35k deadline was Nov 12, 2026 — closed.)*
- **Submission & Queue Rules:**
  - **1 submission per day** max (~5–6 submissions left total!)
  - **2 final submissions** selected for Private LB judging
  - **Current queue turnaround (Topic 760471):** ~8–9h queue + ~2–2.5h scoring = **~20–24 hours end-to-end**. Plan submissions early in the UTC day; do NOT leave critical runs to Dec 2 afternoon.
  - **Tie-breaker:** Earlier submission timestamp wins!

---

## 2. Current Leaderboard Reality (as of 2026-11-26)

- **Main Public LB (~58 public tasks out of ~120 hidden private-repo tasks; ~0.017 per task):**
  - **#1 through #18 are ALL tied at `0.24`** (~14/58 solved!)
  - **#19–#25+ are at `0.22`** (~13/58 solved)
  - A simple 4-file no-training public notebook (`bliverrigpdoge/lb-0-22-3-tweaks-40-tool-calls-no-training`) already scores **`0.22`**!
  - **Strategic implication:** Breaking **`0.26–0.32+`** cleanly with strong offline holdout stability puts you in immediate **1st-place contention for \$37,000**.
- **Small Model Bonus Public LB (updated `2026-11-25 23:54 UTC`):**
  - **#1 & #2 (`amunozo`, `Deomai`) are at ONLY `0.12`** (~7/58 solved!)
  - **#3 through #20 are ALL at `0.10`** (~6/58 solved!)
  - **Strategic implication:** Reaching **`0.16–0.20+`** with E4B (using calibrated low-think + edit-reliability + `ParallelAgent` best-of-N selection) is a massive shot at winning the **\$10,000 Small Model Bonus**.

---

## 3. Exact Harness & Hardware Constraints (`HARNESS_README.md`)

- **Evaluation Hardware:** 4× NVIDIA L4 GPUs (`96 GB` VRAM total, `tensor_parallel_size=4`, `max_model_len=32768`, vLLM with `tool_call_parser="gemma4"` and `reasoning_parser="gemma4"`).
- **Kaggle Interactive 4×L4 Quota:**
  - Available ONLY on notebooks attached to this competition.
  - **2× GPU quota burn rate** (`30h/week` quota = **15 real 4×L4 hours/week**).
  - Our quota resets `2026-11-28 00:00 UTC` → **30 real 4×L4 hours available across the 6-day sprint**!
  - **MUST have internet DISABLED** on all 4×L4 notebooks (rules violation = ban).
- **Allowed Base Models (exactly ONE per submission):**
  - `gemma-4-31b-it-qat-w4a16-ct` (~16–18 GB)
  - `gemma-4-12b-it-qat-w4a16-ct` (~6–8 GB)
  - `gemma-4-e4b-it-qat-w4a16-ct` (~3–4 GB) — eligible for \$10k Small Model Bonus
  - `gemma-4-e2b-it-qat-w4a16-ct` (~2–3 GB) — eligible for \$10k Small Model Bonus
- **Submission Format (`submission.zip`, `< 3 GiB` unpacked):**
  - Declarative Google ADK YAML only (NO `agent.py`).
  - Allowed extensions: `.yaml`, `.yml`, `.md`, `.txt`, `.py` (ONLY inside `skills/*/scripts/`), `.json` (`adapter_config.json`), `.safetensors`.
  - Supports `LlmAgent`, `SequentialAgent`, `ParallelAgent`, `LoopAgent`, `AgentTool`, `!include`, multi-LoRA per subagent (`adapters/<name>/`), and **custom ADK Skills (`skills/<name>/SKILL.md` + `scripts/*.py` executed inside Container A via `run_skill_script`)**!
- **Predefined Tools (9):** `run_command`, `submit_patch` (free), `get_status` (free), `read_file` (150 lines / 10k chars cap), `edit_file` (3-tier exact/flexible/regex), `write_file`, `get_code_neighbors`, `search_similar_code`, `get_code_subgraph`.
- **Two-Container Grading & Global Limit:**
  - **12-hour global scoring wall-clock** across ~120 hidden test tasks (~6 min avg ceiling; keep avg <= 4.5 min).
  - Container A (`4 GiB` RAM, `2 vCPU`, `network_mode="none"`) executes agent; Container B applies `agent_patch`, **strips and resets all test files (`tests/`, `test_*.py`, `*_test.py`) and config files (`pytest.ini`, `conftest.py`, `pyproject.toml`, `setup.cfg`, `tox.ini`)**, applies hidden `test_patch`, and runs `pytest --junitxml`.

---

## 4. Crucial Empirical Findings from Top Competitors (Forum Intel)

1. **Variance dominates single runs (Topics 761941 & 760014):**
   - Even at `temperature=0.0`, vLLM continuous batching changes token trajectories! Over 10 runs of 114 tasks, a fixed E4B config ranged from `11` to `15` (mean `12.90`, SD `1.52`). Identical 31B zips swing `±3` tasks on Public LB (`0.15` → `0.20`).
   - **Rule:** Never judge `< 2` task deltas from 1 draw; evaluate on Holdout-40 × 2 draws and pick finals by mean.
2. **E4B Thinking Budget Trap (Topic 760014 — 1,800+ trials):**
   - `thinking_budget=4096` **hurt E4B by -37.5%** (`10/114` vs `16/114` for zero-think!). Sweet spot for E4B: **`0` or `512–768`**.
   - Setting `include_thoughts: false` exploded tool JSON errors `3 → 132`. Keep `include_thoughts: true`!
   - Cutting `max_output_tokens` from `4096 → 2560` doubled edit errors (`53 → 121`). Keep `max_output_tokens >= 8192`!
3. **Where E4B actually fails (Topic 761941 & 760014):**
   - Finds the right file in **60–72%** of tasks (`27–29/40`), yet solves only ~13%!
   - **~40% of E4B `edit_file` calls fail** because `old_string` doesn't match!
   - Meanwhile **Pass@5 = 22.8%** (vs Pass@1 = 14%) and union across configs = **34.3%** — proving the raw capability is there; edit execution and candidate selection are the bottleneck!
4. **The Test Double-Trap (Topic 760014):**
   - In **65.7%** of tasks, existing tests pass on unmodified code (false-positive verification).
   - In **34.3%** of tasks, the issue is a spec change where old tests assert buggy behavior — naive "revert if existing tests fail" **destroys valid fixes**!
   - **Solution:** Measure **before/after test deltas** + syntax checks rather than blind pass/fail gating.
5. **Naive 31B→E4B LoRA SFT/DPO Distillation Hurt (Topic 760014):**
   - Pure base E4B beat SFT and DPO LoRA (`14–16/114` vs `12.9/114` and DPO collapse `1/20`) because small trajectory sets imported long 31B exploration habits that timed out E4B and overfit to public repos.
6. **Subtle Harness Pitfalls (Topics 761941, 745998, 761004):**
   - Use **`{hints?}`**, NOT `{hints}` (bare `{hints}` raises `KeyError` on tasks without hints!).
   - Pin `{problem_description}` at the bottom of `system.md` so ADK's `EventsCompactionConfig` (`compaction_interval=15`, `token_threshold=14336`) never wipes the issue!
   - After `submit_patch`, any final text response ends the **entire** run — in a `SequentialAgent`, **only the final subagent** may hold `submit_patch`!
   - Put scratch scripts in `/tmp/` (persists across calls & subagents; excluded from `git diff`). Shell `cwd` does NOT persist — start commands with `cd /workspace &&`.
   - Public repos (`fastapi`/`httpx`) lack `async def` nodes in precomputed graphs, though the host confirmed private repos have `0` `async def` targets and <= 1.8% `async def` functions overall (Topic 745998).
   - Silent `0.00` COMPLETE runs happen occasionally on Kaggle backend (Topic 761004) — always check submission API `total_bytes` (~85–105 KB normal vs ~3 KB crash).
   - Omit `thinking_level` in `sampling.yaml` on vLLM; use `thinking_budget` + `include_thoughts: true` instead.
