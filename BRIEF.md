# BRIEF — Sandhi (सन्धि)

*One page (<= 80 lines). Read in 3 minutes. Rewritten whenever state changes.*

**What this is:** Deterministic AST-grounded patch engine and local-first open-weight SWE agent runtime for Gemma 4 (2B–31B) — competing as team **Vimarsha** for the \$65k Main + \$10k Small Model prizes in Kaggle's Gemma 4 Developer Agent Competition (deadline `2026-12-02 23:59 UTC`) and built to ship as an Apache 2.0 developer product.
**Repo:** `https://github.com/Pushkar0997/sandhi` (private during competition) · **Ledger:** `EXPERIMENTS.md`

---

## Where things stand

**Milestone:** Both Final Track Champions **VERIFIED & LOCKED** (530+ live 4×L4 runs); Track 2 E4B **LIVE IN LB SCORING (`ref=59050127`)**; Track 1 **`31B v3`** packed and queued for immediate upload next!
**Exit criteria:** Confirm `ref=59050127` E4B LB score + `total_bytes`, upload verified `dist/sandhi_31b_v3_50546dddc5a2.zip` (`51.25%`), and lock both final submission slots (`1× 31B + 1× E4B`) before `2026-12-02 20:00 UTC`.
**Progress:** Synced onto `main` & `feat/m0-eval-01-holdout-harness` (`EXPERIMENTS.md` logs all 14 postmortems & 530+ live runs):
- **Track 2 Champion — LIVE ON LB (`ref=59050127`, `E4B v2`, `459798db7d0c`):** **`7.5 ± 1.5 / 40 (18.75%)`** (Pass@2 **`25.0%`**, `0/80` timeouts, `3.98h@120t / 4.91h@150t`). Beat `v1` (`13.75%`), `v3` (`17.5%`), `v4` (`13.75%`).
- **Track 1 Champion — PACKED & READY (`31B v3`, `50546dddc5a2`):** **`20.5 ± 0.5 / 40 (51.25%)`** (`20/40` & `21/40`, Pass@2 **`23/40 = 57.5%`**, **`requests 14/14 = 100%`**, `5.06%` edit errs, Stage-1 `~7.5h@120t / ~9.4h@150t`). Beat `v0` (`47.5%`) and crushed `v4` (`17.0/40 = 42.5%`, `0` gains / `6` losses — proved `think=1024` is 31B's exact accuracy floor!). Packed at `dist/sandhi_31b_v3_50546dddc5a2.zip` (`4,221 B`).
**Next:** Tomorrow (Nov 29): check `ref=59050127` E4B LB score & `total_bytes`, then upload `dist/sandhi_31b_v3_50546dddc5a2.zip` on Pushkar's go-ahead as soon as `ref=59050127` finishes scoring!
**Active remote resources:**
- **0 running Kaggle GPU notebooks**, 0 Codespaces, 0 background timers (`time_reserved = 0s`).
- Weekly Kaggle GPU quota: `105,423.7s / 108,000s` (`29.28h / 30.0h`, `42.9` GPU mins unused, resets `2026-12-05`).
- Pending Kaggle LB submission: `ref=59050127` (`Vimarsha`, `E4B v2`, queued `2026-11-28T11:22:44Z`).

---

## Prompt for the next session

Copy into a fresh session tomorrow:

```
Read BRIEF.md, EXPERIMENTS.md, AGENTS.md, CONTRACT.md, spec/evals.md, spec/tasks.md, and top entry of AGENT_LOG.md.
Check Kaggle LB ref=59050127 (Vimarsha E4B v2) score & total_bytes. Once it completes, verify dist/sandhi_31b_v3_50546dddc5a2.zip (51.25% H40, 14/14 requests, ~7.5h@120t / ~9.4h@150t) and ask Pushkar for go-ahead to upload it as our Track 1 Flagship LB submission!
```

---

## Three things most likely to break

1. **Kaggle 12h LB timeout cliff (`D-006`):** NEVER submit a 31B config with Stage-1 `mean_s > 235s` (`> 10h` @ 150 tasks) — timeout loses the entire 25–35h queue slot with zero partial score.
2. **ADK & line-ending traps:** `.gitattributes` enforces `eol=lf` so Windows & Linux digests match (`459798db7d0c`, `50546dddc5a2`). Kebab-case skill names; `{hints?}`; `submit_patch` only on final step; `/tmp` scripts strictly via `run_command` heredoc (NEVER `write_file`).
3. **Kaggle queue & final selection:** Max 1 pending LB submission (~25–35h queue) & 1/day; cannot select a pending submission — ensure BOTH final slots (`1× 31B v3 + 1× E4B v2`) finish scoring and are explicitly selected before `2026-12-02 20:00 UTC`.

---

## Where everything is

| Need | File |
|---|---|
| Complete scoreboard, architectures & 14 mistake postmortems | `EXPERIMENTS.md` |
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
