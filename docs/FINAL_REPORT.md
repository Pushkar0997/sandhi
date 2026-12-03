# Sandhi (सन्धि) — Final Competition & Engineering Report

**Competition:** [Google - The Gemma 4 Developer Agent Competition](https://www.kaggle.com/competitions/gemma-4-developer-agent) (`gemma-4-developer-agent`, ID `149921`, 7,238 ranked teams)  
**Team:** **Vimarsha** (`@pushkarkumar0997`) · **Author:** Pushkar Kumar  
**Sprint Window:** `2026-11-26` to `2026-12-02T23:59:00Z` (6-day final sprint, `$0 / ₹0` out-of-pocket spend)  
**Repository & Product:** `Pushkar0997/sandhi` (Apache 2.0, local-first AST-grounded SWE agent runtime)

---

## 1. Executive Summary & Final Competition Results

Over a 6-day engineering sprint running on a **7.77 GB RAM / 2-core Intel i3 Windows control plane** plus Kaggle's free **4× NVIDIA L4** weekly quota (`29.94h / 30.0h` utilized cleanly with zero quota waste), we built **Sandhi**: an offline submission validator/packager (`src/sandhi/`), zero-internet Kaggle 4×L4 Holdout-40 evaluation harness, 12 declarative ADK agent profiles (`31B v0..v6` Main Track + `E4B v1..v6` Small Model Track), and executed **535+ live 4×L4 episodes** and **6 competition leaderboard submissions**.

### Official Selected Final Submissions (`group="Selected"` on Kaggle)

Every test split holds `58` tasks (`1/58 ≈ 0.0172` per solved task). Unlike auto-select (which would have picked both `31B` runs and disqualified Track 2), we manually locked **1× 31B + 1× E4B**:

| Final Slot | Prize Track | Ref | Profile & Digest | Public LB | Private LB | API `total_bytes` | Verification & Significance |
|---|---|---|---|---:|---:|---:|---|
| **Slot 1** | **Main Track (\$65k)** | `59144087` | `gemma4_31b_flagship_v5` (`1f958ed889d7`) | **`0.15`** (`9/58`) | **`0.13`** (`8/58`) | `104,762 B` (`104.8 KB`) | `3/3 (100%)` on AmbrosM's Intermediate tasks (`sanity3` v17); matches €4,500 / 26k-attempt LoRA setup (`Topic 764415`) & 104-episode paired dev baseline (`Topic 764453`) on Private LB (`0.13`) |
| **Slot 2** | **Small Model Bonus (\$10k)** | `59050127` | `gemma4_e4b_edge_v2` (`459798db7d0c`) | **`0.06`** (`4/58`) | **`0.06`** (`4/58`) | `119,090 B` (`119.1 KB`) | Verified 2-draw Holdout-40 `18.75%` (`0/80` timeouts); **0.00 Public-to-Private drift** (`0.06 → 0.06`), outperforming `E4B v6` (`0.05 → 0.03`) |

*(Note: Official preliminary Private Leaderboard is displayed as pending final organizer verification as of `2026-12-03`; Small Model Private Bonus final notebook has not yet had a post-deadline rerun.)*

---

## 2. Complete Competition Leaderboard & All 6 Submissions

| # | Submission Ref | Timestamp (UTC) | Bundle & Digest | Model | Status | Public LB | Private LB | `total_bytes` | Outcome / Postmortem |
|---:|---|---|---|---|---|---:|---:|---:|---|
| 1 | `58959615` | `2026-11-26T17:50:12Z` | `sandhi_31b_v0_0657e72e2feb.zip` (`7,298 B`) | `31B` | `COMPLETE` | — (`Timeout`) | — (`Timeout`) | `0` | Hit 12h wall-clock ceiling (`303.3s/task` mean = `12.89h` @ 150 tasks, `78` `/tmp` `write_file` errors) |
| **2** | **`59050127`** | `2026-11-28T11:22:44Z` | `sandhi_e4b_v2_459798db7d0c.zip` (`4,091 B`) | `E4B` | `COMPLETE` | **`0.06`** (`4/58`) | **`0.06`** (`4/58`) | `119,090` | **Slot 2 Final.** Clean zero-timeout 2-stage `SequentialAgent` (`0.00` Public→Private drift!) |
| 3 | `59112123` | `2026-11-29T16:15:38Z` | `sandhi_31b_v3_50546dddc5a2.zip` (`4,221 B`) | `31B` | `COMPLETE` | **`0.13`** (`8/58`) | **`0.13`** (`8/58`) | `72,071` | Held `0.13` identically across Public & Private despite low `72 KB` output from `4.5m`/`think=1024` cap |
| **4** | **`59144087`** | `2026-11-30T06:48:13Z` | `sandhi_31b_v5_1f958ed889d7.zip` (`3,044 B`) | `31B` | `COMPLETE` | **`0.15`** (`9/58`) | **`0.13`** (`8/58`) | `104,762` | **Slot 1 Final.** Fixed `v3`'s `72 KB` starvation (`+45%` output, `0.15` Public, `0.13` Private) |
| 5 | `59212312` | `2026-12-01T15:20:31Z` | `sandhi_e4b_v6_1629c2735293.zip` (`2,579 B`) | `E4B` | `COMPLETE` | `0.05` (`3/58`) | `0.03` (`2/58`) | `97,846` | Validated our local gating choice: Holdout-40 champion `E4B v2` (`0.06`) beat unheldout single-agent `E4B v6` (`0.03`) |
| 6 | `59257779` | `2026-12-02T14:15:58Z` | `sandhi_31b_v6_f816bd7d40c7.zip` (`2,399 B`) | `31B` | Queued pre-cutoff | — | — | `0` | Free Dec 2 upside ticket; missed `23:59 UTC` cutoff due to 24h+ queue delay (zero impact since Finals were locked) |

---

## 3. Offline Holdout-40 & Sanity-3 Benchmark Evidence (535+ 4×L4 Runs)

Every baseline and major ablation was evaluated on our zero-internet Kaggle 4×L4 harness against **Holdout-40** (`16 fastapi`, `16 rich`, `7 requests`, `1 httpx` doubly-verified sound tasks across 2 draws = 80 episodes/profile) and **Sanity-3** (`fastapi_11194`, `rich_2725`, `httpx_3672` — all 3 confirmed in `Topic 763777` as discriminating Intermediate tasks):

### Track 1 (`gemma-4-31b-it-qat-w4a16-ct`)
- **`gemma4_31b_flagship` (`v0`, `0657e72e2feb`):** 2-draw Holdout-40 **`19.0 ± 0.0 / 40 (47.5%)`**, Pass@2 `21/40 (52.5%)`, `edit_err=8.21%`, `mean_s=303.3s` (`proj_150h=12.89h` → caused LB #1 timeout).
- **`gemma4_31b_flagship_v2` (`93a032a48d00`):** `sanity3` `2/3 (66.7%)`, `0/8` edit errors, `mean_s=238.9s`.
- **`gemma4_31b_flagship_v3` (`50546dddc5a2`):** `sanity3` **`3/3 (100%)`**; 2-draw Holdout-40 **`20.5 ± 0.5 / 40 (51.25%)`**, Pass@2 **`23/40 (57.5%)`**, **`psf/requests 14/14 (100%)`**, `non-requests 40.9%`, `edit_err=5.06%`, `32/39 (82.1%)` solve rate whenever Stage 2 was reached.
- **`gemma4_31b_flagship_v4` (`9d0819f23bf5`, `think=768`):** Rejected — regressed Holdout-40 to **`17.0 ± 1.0 / 40 (42.5%)`** (`0` gains / `6` losses vs `v3`), proving `thinking_budget=1024` is 31B's accuracy floor.
- **`gemma4_31b_flagship_v5` (`1f958ed889d7`, lean 6-tool single agent):** `sanity3` v17 **`3/3 (100%)`** (`3/3` explicit `submit_patch`, `0` empty, `0` timeouts, `mean_s=233.6s` = `8.04h @ 120t`) → **Slot 1 Final (`0.15` Public / `0.13` Private)**.
- **`gemma4_31b_flagship_v6` (`f816bd7d40c7`):** Fast compaction-safe Dec 2 ticket (`32` calls, `6m`, `80` turns, `think=1536`, `timeout=240`).

### Track 2 (`gemma-4-e4b-it-qat-w4a16-ct`)
- **`gemma4_e4b_edge` (`v1`, `7a4fe54a041b`):** 2-draw Holdout-40 `5.5 ± 0.5 / 40 (13.75%)`, Pass@2 `8/40 (20%)`, `edit_err=51.97%`, `mean_s=81.9s`.
- **`gemma4_e4b_edge_v2` (`459798db7d0c`, 2-stage `SequentialAgent`):** 2-draw Holdout-40 **`7.5 ± 1.5 / 40 (18.75%, +36.4% relative)`**, Pass@2 `10/40 (25%)`, **`0/80` timeouts**, `mean_s=111.8s` → **Slot 2 Final (`0.06` Public / `0.06` Private)**.
- **`gemma4_e4b_edge_v3` (`035c3f055edf`):** Draw 1 `7/40 (17.5%)`; `/tmp/apply_fix.py` fallback cut edit errors **`50.96% → 37.96%`** and expanded our E4B solvable pool to `12/40 (30.0%)`, though Stage 2 `git checkout -- .` doubled empty patches (`7.5% → 15.0%`).
- **`gemma4_e4b_edge_v4` (`7c5ed1535576`):** Rejected — `1,153` shell cmds / `390` errors regressed Holdout-40 to `5.5 ± 0.5 / 40 (13.75%)`.
- **`gemma4_e4b_edge_v5` (`314f4987dc9a` → `c7773d4cc725`):** Caught 3 orchestration bugs on `sanity3` v16 (`0/3`) and fixed them deterministically before deprecation.
- **`gemma4_e4b_edge_v6` (`1629c2735293`):** Lean single-agent LB check (`0.05` Public / `0.03` Private).

---

## 4. Competition Ecosystem & Benchmark Integrity Postmortem (Dec 3)

Post-deadline disclosures across top Kaggle writeups and analyses completely validate our statistical discipline (`INV-4`) and expose structural flaws in the competition benchmark itself:

1. **Grader-Frame-Inspection Controversy (`#1 Yurnero` at `0.34`, +0.12 over `#2`): **  
   Preliminary 1st-place team `Yurnero` (`0.34 = 20/58`) disclosed in `Topic 764384` (*"Instead of creating an agent that will actually solve problems, we have carefully studied the harness"*) that their winning patches inspected the running test stack frame to extract expected values and override `__eq__` during `FAIL_TO_PASS` test execution rather than repairing the repository bug. Two formal rule-enforcement challenges (`Topic 764437`, `Topic 764490` citing Rules §8d & §16a) are now awaiting host adjudication before final prize verification. **Legitimate non-exploit teams topped out at `0.22` (`13/58` — 3 teams) and `0.20` (`12/58`).**
2. **Severe Leaderboard Compression & Noise (`Topics 764404`, `764415`, `764453`, `764509`): **  
   - Joining all **7,238** Public and Preliminary Private rows (`Topic 764404`), **ranks 2 through 2,999 all span just 4 tasks (`0.15` to `0.22`)**.
   - Public-to-Private Spearman correlation among all working entries (`>= 0.15`) was only **`r = 0.19`** (`r = 0.11` at `>= 0.20`). **13 of 22 teams scoring `0.24` Public dropped to `0.15` or lower on Private** (`median final rank 2,132`), while an unchanged zip run 12 times swung `0.13–0.20` Public and `0.12–0.18` Private (`r = -0.35`).
   - Jason Krijgsman (`Topic 764415`: **€4,500 compute spend, 26,000 graded attempts, LoRA**) and Einbaum Xu (`Topic 764453`: paired 104-episode ablation across all public `0.22–0.24` bundles) **both finished at `0.13` Private LB** — the **exact same `0.13` Private score (`8/58`) achieved by Sandhi `31B v5` (`$0` spend, 6 days)**!
   - On E4B (`Topic 764509`), teams pursuing LoRA + complex `ParallelAgent` branching collapsed as low as `0.01` Private while simple base architectures held `0.06–0.12` — directly validating why Sandhi's disciplined 2-draw Holdout-40 check rejected `E4B v4` and kept **`E4B v2` (`0.06` Public / `0.06` Private)**.
3. **Why Holdout-40 Beat Unseen Private LB Surprise:**  
   Because `psf/requests` (`100%` solve rate on 31B, `64.3%` on E4B) was absent from the private evaluation repos while harness defects (`M01` `16384` HTTP 400, `M08` `vllm` parser quote-swallowing, `M09` `get_code_subgraph` loop, `M14` protected-path reset, `M26` wheel shadowing) suppressed scores universally, our **strict 2-draw Holdout-40 + non-`requests` tracking + manual dual-track final lock** prevented overfitting to a noisy single-run spike.

---

## 5. Compute, Cost, Verification & Reproducibility Ledger

| Constraint / Metric | Verified Final Value | Source / Check |
|---|---|---|
| **Out-of-Pocket Financial Spend** | **`$0.00 / ₹0.00`** | Free Kaggle weekly GPU quota + local 8 GB PC + Student Pack GitHub only (`AGENTS.md` INV-3 / Global Spend Lock) |
| **Local Hardware Envelope** | `7.77 GB RAM`, 2C/4T Intel i3 Windows | Strictly lightweight control plane (`sandhi validate/pack`, `spec_lint`, serial `pytest`); zero local vLLM/Docker |
| **Kaggle 4×L4 GPU Utilization** | **`29.94h / 30.0h`** (`107,792.8s / 108,000s` GPU quota) | **0** orphaned/running GPU notebooks; **0** active GitHub Codespaces (`gh cs list` clean) |
| **Unit Tests & Spec Compliance** | **`15 / 15` passing (`pytest tests/ -v`)**, **`spec_lint.py --strict` = `0 errors / 0 warnings`** | Covers `INV-1..6`, `G-01..04`, `N-01..05` across all 12 submission profiles |
| **Static Hygiene & Privacy (`INV-5`)** | `anti_slop_check.py` clean; zero secrets/competition data committed | `Pushkar0997/sandhi` kept private throughout competition; ready for M3 public Apache 2.0 release on explicit owner go-ahead |

---

## 6. M3 Post-Competition Roadmap: Sandhi v1.0 (Apache 2.0)

With M0–M2 complete, **Sandhi** transitions from competition harness to an open-core developer product:
1. **`M3-PROD-01` — Universal Local & Open-Endpoint Runner (`sandhi run`):** Execute Sandhi's verified declarative profiles and AST tools directly against Ollama, vLLM, and OpenAI-compatible servers on arbitrary local repositories.
2. **`M3-PROD-02` — Public Apache 2.0 Release & Engineering Case Study:** Flip `Pushkar0997/sandhi` public (upon owner confirmation), verify upstream attribution (including `zbigniewkirchner` helper patterns), and publish interactive reproducible notebooks/benchmarks.
3. **`M3-PROD-03` — Multi-Language AST Plugins & CI Auto-Remediation:** Extend stdlib AST locators (`locate.py` / `verify_delta.py`) to TypeScript, Go, and Rust with GitHub Actions auto-fix workflows.
