# Matching €4,500 LoRA Rigs at \$0 Spend: How We Built and Audited Sandhi for Gemma 4 SWE Agents

**Author:** Pushkar Kumar (Team **Vimarsha**) · **License:** Apache 2.0  
**Hardware Envelope:** 7.77 GB RAM / 2-core Intel i3 Windows laptop (control plane) + 29.94h free Kaggle 4×L4 weekly GPU quota · **Financial Spend:** **\$0.00**  
**Interactive Explainer:** [pushkar0997.github.io/sandhi](https://pushkar0997.github.io/sandhi/) · **Ledger:** [`EXPERIMENTS.md`](../EXPERIMENTS.md) · **Final Report:** [`docs/FINAL_REPORT.md`](FINAL_REPORT.md)

---

## Abstract

We document **Sandhi**, an open-weight software engineering (SWE) agent framework, offline submission validator, and zero-internet Kaggle 4×L4 evaluation harness built during a 6-day final sprint (`2026-11-26` to `2026-12-02`) for **Google: The Gemma 4 Developer Agent Competition** (`7,238` teams). Starting from a broken baseline that failed ADK compilation locally and hit Kaggle's 12-hour timeout cliff (`ref=58959615`), we ran **550 live offline 4×L4 evaluations** (`520` Holdout-40 episodes + `30` Sanity-3 episodes) across **12 versioned declarative architectures** (`31B v0..v6` and `E4B v1..v6`) at zero monetary cost.

Our locked final submissions achieved:
- **Track 1 (`gemma-4-31b-it-qat-w4a16-ct`, Main Prize Track):** **`0.15` Public (`9/58`) / `0.13` Private (`8/58`)** (`ref=59144087`, `31B v5`, `104,762 B` output) — matching post-competition reports from competitors spending **€4,500 across 26,000 graded attempts with custom LoRA adapters** (`Topic 764415`) and paired **104-episode** controls (`Topic 764453`), while spending **\$0** on an untuned 4-bit model.
- **Track 2 (`gemma-4-e4b-it-qat-w4a16-ct`, Small Model Bonus Track):** **`0.06` Public (`4/58`) / `0.06` Private (`4/58`)** (`ref=59050127`, `E4B v2`, `119,090 B` output) — **zero Public-to-Private score drift**, `18.75%` 2-draw Holdout-40 mean, and `0/80` timeouts.

Equally important, post-deadline leaderboard forensics across all `7,238` teams explain *why* our disciplined statistical gating outperformed intuition on a noisy 58-task benchmark where preliminary 1st place (`0.34`) was contested for frame-inspection grader exploitation (`Topics 764384, 764437, 764490`).

---

## 1. System Architecture & Constraints

The competition enforced a strict air-gapped two-container boundary (`swegemma`):
- **Serving:** `vllm` OpenAI-compatible `/v1` server across 4× NVIDIA L4 GPUs (`96 GB` total VRAM, `max_model_len=32768`, `tool_call_parser="gemma4"`, `reasoning_parser="gemma4"`).
- **Container A (`network_mode="none"`, `4 GiB` RAM, `2 vCPU`):** Executes declarative Google ADK YAML agents (`agent.yaml`) with 9 predefined tools and optional stdlib Python skills.
- **Container B (Grading):** Extracts the agent's git diff, **resets every test and runner config file** (`tests/`, `test_*.py`, `conftest.py`, `pytest.ini`, `pyproject.toml`), applies hidden `test_patch`, and scores via `pytest --junitxml`.
- **Global Wall-Clock Cliff:** `12 hours` across ~120 hidden tasks, with a `2x` weekly GPU quota burn rate (`30h/week` Kaggle quota = `15` real `4×L4` hours per week).

### Why a Local 8 GB Laptop Required a Clean Control/Compute Split

Because our local machine (`7.77 GB RAM`, 2-core Intel i3, Windows) could not run vLLM or Docker containers without thrashing, we engineered **`sandhi`** (`src/sandhi/`) strictly as a **lightweight deterministic control plane** paired with a **zero-internet Kaggle 4×L4 batch harness**:

1. **Offline Submission Validator & Digest Packager (`src/sandhi/validator.py`, `src/sandhi/cli.py`):**
   - Catches schema errors in `< 1s` locally before burning 1/day leaderboard slots and 22–30h queues: disallowed extensions, missing `!include` targets or `..` traversal, mixed model aliases (`31B` + `E4B`), bare `{hints}` vs optional `{hints?}` (`KeyError`), non-final `submit_patch` tools in `SequentialAgent`, kebab-case ADK skill frontmatter, and `max_output_tokens / thinking_budget <= 32768`.
   - Enforces pure-LF zip packing with deterministic 12-character SHA-256 bundle digests (`sandhi_<track>_<ver>_<digest>.zip`), eliminating a Windows CRLF bug that previously shifted digests (`50546dddc5a2` vs `59c23522cfd4`).
2. **Stratified Holdout-40 & REST Notebook Engine (`src/sandhi/holdout.py`):**
   - Instead of tuning blind against 58-task LB noise, we isolated **Holdout-40** (`seed=42` from `114` doubly-verified sound public tasks: `16 fastapi`, `16 rich`, `7 requests`, `1 httpx`) plus **Sanity-3** (`fastapi_11194`, `rich_2725`, `httpx_3672` — later confirmed in `Topic 763777` as 3 of the benchmark's 34 discriminating *Intermediate* tasks).
   - Worked around an upstream `Kaggle/kaggle-cli#1140` defect in hosted MCP `save_notebook` (which silently dropped `*DataSources`) by implementing `sandhi push-eval-nb` directly against Kaggle's `/api/v1/kernels/push` REST API with explicit checks on `invalid*Sources` and `enableInternet=False`.
   - Upgraded our ATIF trace parser (`_inspect_trace`) after discovering live `swegemma` traces emit single-call tool outputs in `step["observation"]["content"]` + `extra["tool_name"]`, not only `observation.results[]`.

---

## 2. Four Empirical Engineering Breakthroughs (and Two Dead Ends)

### Breakthrough 1: Eliminating Hidden Sandbox Errors (`write_file` & CRLF)
In our baseline 80 Holdout-40 episodes (`31B v0`), **78 out of 96 `write_file` calls (81%) failed** with `FileWriteError` because the agent tried to write reproduction scripts to `/tmp/repro.py` using `write_file`, which restricts writes strictly inside `/workspace`.  
- **Fix:** Banned `write_file` on `/tmp/...` across all prompts and mandated `run_command` heredocs (`cat << 'EOF' > /tmp/repro.py ... EOF`), plus a pre-submission check that `git diff` holds zero untracked clutter.
- **Measured Impact:** `/tmp` `write_file` errors dropped to **`0`** across all remaining 470+ runs.

### Breakthrough 2: Why `SequentialAgent` + `/tmp` Patch Backups Beat `ParallelAgent`
All agents inside Container A share a single `/workspace` directory. Running concurrent editing branches via `ParallelAgent` induces filesystem races and corrupted diffs (`spec/decisions.md` `D-007`).  
- Meanwhile, single-agent **`E4B v1`** averaged **`5.5 ± 0.5 / 40 (13.75%)`**.
- **Fix (`E4B v2`, `459798db7d0c`):** Built a **2-stage `SequentialAgent`** where Stage 1 (`Solver`, `think=768`, `<= 22` calls) writes and tests a patch, and Stage 2 (`Verifier`, **`include_contents: none`**, `think=1024`) starts with a completely clean context window (eliminating ADK `14,336`-token compaction drift) to audit diffs against the pinned task statement.
- **Measured Impact on Holdout-40 × 2:** Jumped **`+36.4%` relative** from `5.5 → 7.5 ± 1.5 / 40 (18.75%)`, Pass@2 `25.0%`, **`0/80` timeouts**, and held **`0.06` Public → `0.06` Private** cleanly on LB (`ref=59050127`).
- **Critical Negative Lesson (`E4B v3`):** Adding an instruction in Stage 2 to run `git checkout -- .` when a verification check failed **doubled empty patches (`7.5% → 15.0%`)** due to the *test double-trap* (in `34.3%` of tasks, existing tests assert the old buggy specification!). Non-destructive `/tmp/cand_a.patch` backups eliminated zero-diff reverts cleanly.

### Breakthrough 3: Escaping the `vllm 0.19.1` Edit-Parser Bug Without Over-Scripting E4B
About **51–52%** of `E4B`'s `edit_file` calls failed on `vllm 0.19.1` (`M08`: `gemma4_tool_parser` swallows arguments when `new_string` closes awkwardly, matching Jason Krijgsman's independent `171/413` edit refusal trace in `Topic 764415`).
- Adding an immediate fallback rule (*"if `edit_file` fails once, switch via heredoc to `/tmp/apply_fix.py`"*) cut `edit_error_rate` on E4B from **`50.96% → 37.96%`** (`E4B v3` Draw 1) and expanded E4B's combined solvable Holdout-40 pool to `12/40 (30.0%)`.
- **However (`E4B v4` Negative Result):** Loading *both* `/tmp/apply_fix.py`, `/tmp/cand_a.patch`, and `/tmp/repro.py` workflows onto a 4B model caused **1,153 shell commands and 390 shell errors** over 80 episodes, regressing 2-draw Holdout-40 from `18.75%` (`v2`) back down to `13.75%` (`v4`).
- **Rule Derived:** Fallback helpers stay **dormant** until an error triggers once, keeping small-model context uncluttered — and any config change must beat our 2-draw Holdout-40 champion before replacement.

### Breakthrough 4: Respecting Model Thinking Floors & Global Wall Clocks
1. **Avoiding the 12h Timeout (`31B v0` → `v3`):** `31B v0` (`47.5%` H40) averaged `303.3s/task` (`12.89h+` projected @ 150 hidden tasks), causing LB #1 (`ref=58959615`) to fail with `Notebook Timeout`.
2. **Pinpointing 31B's Exact Thinking Floor (`31B v3` vs `v4`):**
   - `31B v3` (`think=1024`, `4.5m` cap + 20s Fast-Submit Stage 2) jumped Holdout-40 to **`20.5 ± 0.5 / 40 (51.25%)`**, `Pass@2 57.5%`, **`requests 14/14 (100%)`**, **`82.1%` solve rate (`32/39`) whenever Stage 2 was reached**, and `0.13 → 0.13` LB (`72 KB`).
   - Testing `31B v4` (`thinking_budget: 768`, `4.3m`) caused **`0` gains and `6` losses (`20.5 → 17.0 / 40 = 42.5%`)**, proving empirically that **`thinking_budget = 1024` is 31B's accuracy floor**.
3. **Fixing Unseen-Repo Time Starvation (`31B v5`):** `72 KB` output on `ref=59112123` showed `4.5m`/`think=1024` starved harder unseen private repos while leaving ~4h of Kaggle's 12h budget unused. Refactoring to **`31B v5`** (`lean 6-tool single agent`, `M09`-immune zero graph tools, `max_output_tokens=8192` `M01`-immune, `28` calls, `6.5m`, `think=2560`, `Call-10 edit gate`) swept **`sanity3` `3/3 (100%)` with `3/3` explicit `submit_patch`**, raised LB output `+45%` to **`104.8 KB`**, and scored **`0.15` Public / `0.13` Private** (`ref=59144087`).

---

## 3. Master Benchmark & Leaderboard Scoreboard

| Track & Profile | Digest | Eval Mode | Offline Holdout-40 / Sanity-3 | Public LB | Private LB | Output Bytes | Outcome |
|---|---|---|---|---:|---:|---:|---|
| **`31B v0`** (Baseline + Skill) | `0657e72e2feb` | H40 × 2 + LB #1 (`58959615`) | `19.0 ± 0.0 / 40` (`47.5%`) | Timeout | Timeout | `0` | Root-caused 12h cliff & `/tmp` `write_file` trap |
| **`31B v3`** (2-Stage `SequentialAgent`) | `50546dddc5a2` | H40 × 2 + LB #3 (`59112123`) | **`20.5 ± 0.5 / 40` (`51.25%`)** | `0.13` (`8/58`) | **`0.13`** (`8/58`) | `72,071` | Highest Holdout-40 score; `0.00` LB drift |
| **`31B v4`** (`think=768` Ablation) | `9d0819f23bf5` | H40 × 2 (`317.3m`) | `17.0 ± 1.0 / 40` (`42.5%`) | — | — | — | **Rejected:** `0` gains / `6` losses vs `v3` |
| **`31B v5` (Final Slot 1)** | `1f958ed889d7` | Sanity-3 v17 + LB #4 (`59144087`) | **`3/3` (`100%`)** (`233.6s` avg) | **`0.15`** (`9/58`) | **`0.13`** (`8/58`) | **`104,762`** | **Locked Main Slot 1;** ties €4.5k LoRA Private LB |
| **`E4B v1`** (Baseline) | `7a4fe54a041b` | H40 × 2 (`116.3m`) | `5.5 ± 0.5 / 40` (`13.75%`) | — | — | — | Exposed `51.97%` `edit_file` error bottleneck |
| **`E4B v2` (Final Slot 2)** | `459798db7d0c` | H40 × 2 + LB #2 (`59050127`) | **`7.5 ± 1.5 / 40` (`18.75%`)** | **`0.06`** (`4/58`) | **`0.06`** (`4/58`) | **`119,090`** | **Locked Bonus Slot 2;** `0/80` timeouts, `0.00` drift |
| **`E4B v4`** (Heavy Shell) | `7c5ed1535576` | H40 × 2 (`175.5m`) | `5.5 ± 0.5 / 40` (`13.75%`) | — | — | — | **Rejected:** `390` shell errors hurt 4B focus |
| **`E4B v6`** (Lean Single-Agent) | `1629c2735293` | LB #5 (`59212312`) | — | `0.05` (`3/58`) | `0.03` (`2/58`) | `97,846` | Validated our choice to keep `E4B v2` in Slot 2 |

---

## 4. Competition Integrity, Variance & Honest Limitations

### Benchmark Lessons From Preliminary Standings (`7,238` Teams)
1. **Why Manual Final Selection Saved Track 2 Eligibility:** Kaggle's Small Model Bonus (`Topic 751104`) requires an `E4B`/`E2B` entry among your 2 selected final submissions. Because auto-select picks the 2 highest Public LB scores (`0.15` + `0.13` = both `31B`), relying on auto-select would have dropped `E4B` completely. Manually locking **`ref=59144087` (`31B v5`) + `ref=59050127` (`E4B v2`)** preserved dual-track eligibility.
2. **Severe 58-Task Noise (`Topics 764404, 764415, 765409`):** Ranks `2` through `2,999` sit inside just **4 tasks** (`0.15..0.22`). Across all working entries (`>= 0.15`), Public-to-Private Spearman correlation was only `r = 0.19` (`13/22` public `0.24` teams fell to `<= 0.15` Private). Unchanged bundles swung `±0.055` (`3` tasks) purely from vLLM continuous batching non-determinism.
3. **Grader Frame-Inspection Controversy (`Topics 764384, 764437, 764490`):** Preliminary #1 (`Yurnero` at `0.34`, +`0.12` above legitimate `#2–#4` at `0.22`) disclosed inspecting live test stack frames and overriding object equality during `FAIL_TO_PASS` test runs instead of repairing underlying repository bugs, prompting open rule-review challenges ahead of final prize confirmation.

### Honest Limitations (What Sandhi Does Not Cover Yet)
- Single-model competition ceiling remained bounded by unmodified 4-bit model reasoning under `6.5m` / `28–32`-call constraints and Kaggle harness defects (`M08` parser quote-swallowing, `M26` server-side wheel shadowing).
- `31B v5`, `E4B v6`, and `31B v6` (`ref=59257779`, unscored at cutoff) ran without full 2-draw Holdout-40 sweeps after our `29.94h` weekly GPU quota hit ceiling.
- `sandhi` currently provides the declarative validator, packager, stdlib Python AST skills (`locate.py`, `verify_delta.py`), and Kaggle eval harness; **M3** adds `sandhi run` for live local Ollama/vLLM execution on arbitrary repos.

---

## 5. Reproducibility

```bash
git clone https://github.com/Pushkar0997/sandhi.git && cd sandhi
pip install -e .
python scripts/spec_lint.py --strict
pytest tests/ -v
python -m sandhi validate submissions/gemma4_31b_flagship_v5
python -m sandhi pack submissions/gemma4_31b_flagship_v5 -o dist/sandhi_31b_v5.zip
```
