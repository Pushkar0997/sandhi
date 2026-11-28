# BRIEF — Sandhi (सन्धि)

*One page (<= 80 lines). Read in 3 minutes. Rewritten whenever state changes.*

**What this is:** Deterministic AST-grounded patch engine and local-first open-weight SWE agent runtime for Gemma 4 (2B–31B) — competing as team **Vimarsha** for the \$65k Main + \$10k Small Model prizes in Kaggle's Gemma 4 Developer Agent Competition (deadline `2026-12-02 23:59 UTC`) and built to ship as an Apache 2.0 developer product.
**Repo:** `https://github.com/Pushkar0997/sandhi` (private during competition) · **Ledger:** `EXPERIMENTS.md`

---

## Where things stand

**Milestone:** Track 2 E4B Champion **LIVE IN LB SCORING (`ref=59050127`)**; Track 1 `31B v3` verified **`51.25%`** (`20.5/40`) and final **`31B v4`** shootout running tonight!
**Exit criteria:** Confirm `ref=59050127` E4B LB score + `total_bytes`, select final Track 1 winner (`31B v3` vs `31B v4`), and submit Track 1 champion as soon as `ref=59050127` finishes scoring.
**Progress:** Synced onto `main` & `feat/m0-eval-01-holdout-harness` (`EXPERIMENTS.md` logs 450+ live runs & 13 postmortems):
- **Track 2 LB Submit #2 (`ref=59050127`, `2026-11-28T11:22Z`, `PENDING`):** Submitted verified #1 E4B Champion `dist/sandhi_e4b_v2_459798db7d0c.zip` (`4,091 B`, **`18.75%`** H40, Pass@2 `25%`, **`0/80` timeouts**, `4.91h` @ 150 tasks). Beat `E4B v4` (`13.75%`, `390` shell errors).
- **Track 1 NEW CHAMPION (`31B v3`, `50546dddc5a2`):** Full 2-draw Holdout-40 = **`20.5 ± 0.5 / 40 (51.25%)`** (`20/40` & `21/40`, Pass@2 **`23/40 = 57.5%`**, **`requests 14/14 = 100%`**, `5.06%` edit errs, `~7.5h@120t / ~9.4h@150t`). Packed in `dist/sandhi_31b_v3_50546dddc5a2.zip` (`4,221 B`).
- **Track 1 Final Shootout (`31B v4`, `9d0819f23bf5`):** Fixes `31B v3`'s `/tmp` debug-script paralysis (`17/80` empty-at-timeout runs despite `82.1%` Stage-2 win rate!) via `think=768`, max 1 pre-edit repro, edit <= Call 8, `4.3m` cap. **RUNNING NOW** (ETA ~21:15 IST).
**Next:** Collect `31B v4` tonight (~21:15 IST); check `ref=59050127` E4B LB score tomorrow; upload winning 31B zip (`v3` or `v4`) as soon as `ref=59050127` completes!
**Active remote resources:**
- `pushkarkumar0997/sandhi-holdout40-31b-v4` v2 (2 draws × 40 = 80 runs, `RUNNING`, ETA ~21:15 IST)
- 0 Codespaces; Kaggle GPU quota `18.70h / 30.0h` used before `31B v4` (~`11.30h` remaining, resets `2026-12-05`).

---

## Prompt for the next session

Copy into a fresh session to pick up immediately:

```
Read BRIEF.md, EXPERIMENTS.md, AGENTS.md, CONTRACT.md, spec/evals.md, spec/tasks.md, and top entry of AGENT_LOG.md.
Check sandhi-holdout40-31b-v4 v2 completion on Kaggle (compare vs 31B v3 51.25% & Stage-1 runtime), check Kaggle LB ref=59050127 (Vimarsha E4B v2) score & total_bytes, and prepare human-approved upload of our winning 31B champion!
```

---

## Three things most likely to break

1. **Kaggle 12h LB timeout cliff (`D-006`):** NEVER submit a 31B config with Stage-1 `mean_s > 235s` (`> 10h` @ 150 tasks) — timeout loses the entire 25–35h queue slot with zero partial score.
2. **ADK & line-ending traps:** `.gitattributes` enforces `eol=lf` so Windows & Linux digests match (`459798db7d0c`, `50546dddc5a2`). Kebab-case skill names; `{hints?}`; `submit_patch` only on final step; `/tmp` scripts strictly via `run_command` heredoc (NEVER `write_file`); max 1 pre-edit repro (prevent `/tmp` debug-script paralysis).
3. **Kaggle queue & push bugs:** Max 1 pending LB submission (~25–35h queue) & 1/day; always push eval notebooks via `sandhi push-eval-nb` (bypasses `Kaggle/kaggle-cli#1140`), `enableInternet=False`, private.

---

## Where everything is

| Need | File |
|---|---|
| Complete scoreboard, architectures & 13 mistake postmortems | `EXPERIMENTS.md` |
| Unbreakable competition & product invariants | `CONTRACT.md` |
| Agent rules, autonomy & 8 GB PC / cloud routing | `AGENTS.md` |
| Session journal & compute ledger | `AGENT_LOG.md` |
| Competition intel & official `swegemma` harness reference | `docs/COMPETITION_INTEL.md`, `docs/HARNESS_REFERENCE.md` |
| Architecture, sprint plan, backlog, evals & decisions | `spec/architecture.md`, `spec/plan.md`, `spec/tasks.md`, `spec/evals.md`, `spec/decisions.md` |

---

## Standing rules

- Cost ceiling: \$0 extra spend (free Kaggle 4×L4 quota, Student Pack Codespaces, GitHub Actions CI).
- Local PC limit: 8 GB RAM / 2C-4T / no GPU — control plane, validator & serial unit tests only; all vLLM/SWE runs on Kaggle 4×L4 (`enableInternet=False`, private).
- Anti-metric: single-draw LB spikes (noise ±3 tasks) · Real metric: 2-draw Holdout-40 mean + `< 9.5h` 150-task Stage-1 runtime + Private LB.
