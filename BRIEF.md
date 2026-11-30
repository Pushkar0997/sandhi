# BRIEF — Sandhi (सन्धि)

*One page (<= 80 lines). Read in 3 minutes. Rewritten whenever state changes.*

**What this is:** Deterministic AST-grounded patch engine and local-first open-weight SWE agent runtime for Gemma 4 (2B–31B) — competing as team **Vimarsha** for the \$65k Main + \$10k Small Model prizes in Kaggle's Gemma 4 Developer Agent Competition (deadline `2026-12-02 23:59 UTC`) and built to ship as an Apache 2.0 developer product.
**Repo:** `https://github.com/Pushkar0997/sandhi` (private during competition) · **Ledger:** `EXPERIMENTS.md`

---

## Where things stand

**Milestone:** **`31B v5` (`1f958ed889d7`) LIVE IN LB SCORING (`ref=59144087`)** — swept `sanity3` `3/3 (100%!)` (`3/3` explicit `submit_patch`, `8.04h @ 120t`); Dec 1 & Dec 2 slots still open!
**Exit criteria:** Confirm `ref=59144087` (`31B v5`) LB score & `total_bytes` (~overnight Nov 30 / Dec 1 morning), use Dec 1–2 slots for final optimization (31B reroll or lean 28-call E4B), and lock 2 finals (`1× best 31B + 1× best E4B`) before `2026-12-02 20:00 UTC`.
**Progress:** Synced onto `main` & `feat/m0-eval-01-holdout-harness` (`EXPERIMENTS.md` logs 535+ live 4×L4 runs & 15 postmortems):
- **LB #3 Completed (`ref=59112123`, `31B v3`, `0.13`, `72 KB`, ~13.5h):** Zero crash/timeout, but `72 KB` output exposed `4.5m`/`think=1024` starvation on unseen hidden repos.
- **NEW TRACK 1 CANDIDATE (`31B v5`, `1f958ed889d7`):** Lean 6-tool single agent (`28` calls, `6.5m` cap, `36` turns, `think=2560`, `max_out=8192`). **`sanity3` v17 = `3/3 (100%!)`** (`fastapi_11194` 216s, `rich_2725` 142s/12 calls, `httpx_3672` 343s/28 calls; `3/3` explicit `submit_patch`, `0` empty, `0` timeouts, `proj_120_h=8.04h`!). Packed at `dist/sandhi_31b_v5_1f958ed889d7.zip` (`3,044 B`).
- **LB #2 Scored (`ref=59050127`, `E4B v2`, `0.06`, `119 KB`):** Clean baseline on Small Model LB.
**Next:** Get Pushkar's approval to submit `dist/sandhi_31b_v5_1f958ed889d7.zip` right now (Nov 30 slot — queue is fast at ~14h!).
**Active remote resources:**
- **0 running Kaggle GPU notebooks**, 0 Codespaces, 0 background timers.
- **1 pending Kaggle LB submission:** **`ref=59144087`** (`Vimarsha`, `31B v5`, queued `2026-11-30T06:48:15Z`, `3,044 B`).
- Weekly Kaggle GPU quota: `107,792.8s / 108,000s` (`29.94h / 30.0h` — `99.8%` clean utilization, resets `2026-12-05`).

---

## Prompt for the next session

Copy into a fresh session to pick up immediately:

```
Read BRIEF.md, EXPERIMENTS.md, AGENTS.md, CONTRACT.md, spec/evals.md, spec/tasks.md, and top entry of AGENT_LOG.md.
Check latest Kaggle LB submission score & total_bytes for Team Vimarsha, plan our Dec 1–2 final submission slots (31B v5 reroll vs lean 28-call E4B upgrade), and ensure both Final Submissions (1x best 31B + 1x best E4B) are selected before 2026-12-02 20:00 UTC.
```

---

## Three things most likely to break

1. **Kaggle 12h LB timeout cliff & budget balance:** `max_tool_calls: 28` + `max_time_minutes: 6.5` + `max_turns: 36` prevents both `4.5m` starvation (`72 KB`) and `40`-call/`8m` 12h timeouts.
2. **Confirmed Kaggle harness defects (`Topic 762765`):** `M01` (`max_output_tokens <= 8192`), `M08` (`/tmp/apply_fix.py` heredoc fallback), `M09` (zero graph tools), `M14` (never edit `tests/` or runner configs).
3. **Final submission selection:** Explicitly select **1× best 31B + 1× best E4B** (max 2 final slots) on Kaggle before `2026-12-02 23:59 UTC` (`2026-12-03 05:29 IST`) — cannot select a pending submission!

---

## Where everything is

| Need | File |
|---|---|
| Complete scoreboard, architectures & 15 mistake postmortems | `EXPERIMENTS.md` |
| Unbreakable competition & product invariants | `CONTRACT.md` |
| Agent rules, autonomy & 8 GB PC / cloud routing | `AGENTS.md` |
| Session journal & compute ledger | `AGENT_LOG.md` |
| Competition intel & official `swegemma` harness reference | `docs/COMPETITION_INTEL.md`, `docs/HARNESS_REFERENCE.md` |
| Architecture, sprint plan, backlog, evals & decisions | `spec/architecture.md`, `spec/plan.md`, `spec/tasks.md`, `spec/evals.md`, `spec/decisions.md` |

---

## Standing rules

- Cost ceiling: \$0 extra spend (free Kaggle 4×L4 quota, Student Pack Codespaces, GitHub Actions CI).
- Local PC limit: 8 GB RAM / 2C-4T / no GPU — control plane, validator & serial unit tests only; all vLLM/SWE runs on Kaggle 4×L4 (`enableInternet=False`, private).
- Anti-metric: single-draw LB spikes (noise ±3 tasks) · Real metric: verified unseen-repo generalization + `< 10h` runtime + Private LB.
