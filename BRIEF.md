# BRIEF — Sandhi (सन्धि)

*One page (<= 80 lines). Read in 3 minutes. Rewritten whenever state changes.*

**What this is:** Deterministic AST-grounded patch engine and local-first open-weight SWE agent runtime for Gemma 4 (2B–31B) — competing as team **Vimarsha** for the \$65k Main + \$10k Small Model prizes in Kaggle's Gemma 4 Developer Agent Competition (deadline `2026-12-02 23:59 UTC`) and built to ship as an Apache 2.0 developer product.
**Repo:** `https://github.com/Pushkar0997/sandhi` (private during competition) · **Ledger:** `EXPERIMENTS.md`

---

## Where things stand

**Milestone:** M1 (`31B v3` Holdout-40 running) & M2 (`E4B v4` Holdout-40 running, `E4B v5` deterministic ready) on fresh `30.0h` Kaggle GPU quota
**Exit criteria:** Submit #1 verified E4B champion (`proj_150h < 6h`) to Kaggle LB today afternoon (Nov 28); submit #1 verified timeout-proof 31B champion (`proj_150h < 8.5h`) as soon as E4B clears scoring.
**Progress:** Synced cleanly onto `main` & `feat/m0-eval-01-holdout-harness` (`EXPERIMENTS.md` logs all 290+ runs, 11 postmortems & fixes):
- **LB #1 Postmortem (`ref=58959615`, `31B v0`):** Failed with Kaggle 12h `Notebook Timeout` (`303.3s/task` = `12.89h` @ 150 tasks). Fixed in `D-006` (`think=1024`, `4.5m` cap, 20s Stage 2 fast-submit gate).
- **Track 1 Breakthrough (`31B v3`, `50546dddc5a2`):** First 31B profile to sweep **`3/3 (100%)`** on `sanity3` (`0` empty, `0` timeouts, `0%` edit errors). **2-draw Holdout-40 RUNNING now** (`sandhi-holdout40-31b-v3` v2, ETA ~15:15 IST).
- **Track 2 (`E4B`):** Current verified champion `E4B v2` = **`18.75%`** (`7.5±1.5/40`, `0` timeouts). **`E4B v4` (`7c5ed1535576`, `11.1%` edit errs in `sanity3`) 2-draw Holdout-40 RUNNING now** (ETA ~11:55 IST). Deterministic Best-of-2 **`E4B v5` (`c7773d4cc725`)** ready to test right after!
**Next:** Collect `E4B v4` Holdout-40 at ~11:55 IST → smoke-test/run `E4B v5` → human-approved E4B LB upload this afternoon → collect `31B v3` Holdout-40 (~15:15 IST) & pack #1 31B LB zip.
**Active remote resources:**
- `pushkarkumar0997/sandhi-holdout40-e4b-v4` v2 (`147899677`, `RUNNING`, ETA ~11:55 IST)
- `pushkarkumar0997/sandhi-holdout40-31b-v3` v2 (`147984885`, `RUNNING`, ETA ~15:15 IST)
- 0 Codespaces; Kaggle GPU quota `3.32h / 30.0h` used as of 10:41 IST (`26.68h` remaining, resets `2026-12-05`).

---

## Prompt for the next session

Copy into a fresh session to pick up immediately:

```
Read BRIEF.md, EXPERIMENTS.md, AGENTS.md, CONTRACT.md, spec/evals.md, spec/tasks.md, and top entry of AGENT_LOG.md.
Check sandhi-holdout40-e4b-v4 v2 and sandhi-holdout40-31b-v3 v2 completion on Kaggle, compare E4B v2/v4/v5 and 31B v0/v3 2-draw Holdout-40 means + 150-task runtime projections (< 8.5h gate), and prepare human-approved LB submissions for both tracks.
```

---

## Three things most likely to break

1. **Kaggle 12h LB timeout cliff (`D-006`):** NEVER submit a 31B config with `mean_s > 205s` (`> 8.5h` @ 150 tasks) — timeout loses the entire 25–35h queue slot with zero partial score.
2. **ADK & sandbox traps:** Kebab-case skill names; no `..` in `!include`; `{hints?}`; `submit_patch` only on final step; `/tmp` scripts strictly via `run_command` heredoc (NEVER `write_file`); NEVER run unguarded `git checkout -- .` without `/tmp/cand_a.patch` backup; NEVER let an LLM echo `"PASS"` manually (compute bash status).
3. **Kaggle queue & push bugs:** Max 1 pending LB submission (~25–35h queue) & 1/day; always push eval notebooks via `sandhi push-eval-nb` (bypasses `Kaggle/kaggle-cli#1140`), `enableInternet=False`, private.

---

## Where everything is

| Need | File |
|---|---|
| Complete scoreboard, architectures & 11 mistake postmortems | `EXPERIMENTS.md` |
| Unbreakable competition & product invariants | `CONTRACT.md` |
| Agent rules, autonomy & 8 GB PC / cloud routing | `AGENTS.md` |
| Session journal & compute ledger | `AGENT_LOG.md` |
| Competition intel & official `swegemma` harness reference | `docs/COMPETITION_INTEL.md`, `docs/HARNESS_REFERENCE.md` |
| Architecture, sprint plan, backlog, evals & decisions | `spec/architecture.md`, `spec/plan.md`, `spec/tasks.md`, `spec/evals.md`, `spec/decisions.md` |

---

## Standing rules

- Cost ceiling: \$0 extra spend (free Kaggle 4×L4 quota, Student Pack Codespaces, GitHub Actions CI).
- Local PC limit: 8 GB RAM / 2C-4T / no GPU — control plane, validator & serial unit tests only; all vLLM/SWE runs on Kaggle 4×L4 (`enableInternet=False`, private).
- Anti-metric: single-draw LB spikes (noise ±3 tasks) · Real metric: 2-draw Holdout-40 mean + `< 8.5h` 150-task runtime + Private LB.
