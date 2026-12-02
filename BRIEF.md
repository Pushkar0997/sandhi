# BRIEF — Sandhi (सन्धि)

*One page (<= 80 lines). Read in 3 minutes. Rewritten whenever state changes.*

**What this is:** Deterministic AST-grounded patch engine and local-first open-weight SWE agent runtime for Gemma 4 (2B–31B) — competing as team **Vimarsha** for the \$65k Main + \$10k Small Model prizes in Kaggle's Gemma 4 Developer Agent Competition (deadline `2026-12-02 23:59 UTC`) and built to ship as an Apache 2.0 developer product.
**Repo:** `https://github.com/Pushkar0997/sandhi` (private during competition) · **Ledger:** `EXPERIMENTS.md`

---

## Where things stand

**Milestone:** Final 10 hours (`2026-12-02 23:59 UTC` = `Dec 3, 05:29 AM IST`)! All 5 LB runs complete (`31B v5` = `0.15`, `E4B v2` = `0.06`, `E4B v6` = `0.05`); **0 submissions selected on Kaggle UI yet — MUST manually check 2 finals immediately!**
**Exit criteria:** **MANUALLY select 2 Final Submissions (`ref=59144087` `31B v5` `0.15` + `ref=59050127` `E4B v2` `0.06`)** on Kaggle before `2026-12-02 23:59 UTC` (`Dec 3, 05:29 AM IST`); optionally fire 1 last free Dec 2 slot (`31B v5` reroll) only if Pushkar wants a free upside ticket in case queue clears or deadline extends.
**Progress:** Synced onto `feat/m0-eval-01-holdout-harness` (`EXPERIMENTS.md` logs 535+ live 4×L4 runs, 5 LB submissions & 15 postmortems):
- **Slot 1 Pick — Track 1 Main (\$65k): `ref=59144087` (`31B v5`, `0.15`, `104.8 KB`, `COMPLETE`):** `3/3 (100%)` on AmbrosM's 3 Intermediate discriminating tasks; `+45%` bytes over `31B v3` (`72 KB`); matches A100 LoRA competitor's `0.15` (`Topic 763777`).
- **Slot 2 Pick — Track 2 Small Model (\$10k): `ref=59050127` (`E4B v2`, `0.06`, `119.1 KB`, `COMPLETE`):** Verified 2-draw Holdout-40 `18.75%` (`0/80` timeouts), beat `E4B v6` (`ref=59212312`, `0.05`, `97.8 KB`, `COMPLETE`) on both score and output coverage.
**Next:** Pushkar manually checks `ref=59144087` + `ref=59050127` on Kaggle UI RIGHT NOW; decide whether to use Dec 2 free daily slot on a final `31B v5` variance reroll (noting queue is currently 22–30h); after `2026-12-03`, inspect Private LB & open-source `sandhi` (Apache 2.0, M3).
**Active remote resources:**
- **0 running Kaggle GPU notebooks**, 0 Codespaces, 0 background timers, **0 pending Kaggle LB submissions** (Dec 2 daily slot open).
- Weekly Kaggle GPU quota: `107,792.8s / 108,000s` (`29.94h / 30.0h`, resets `2026-12-05`).

---

## Prompt for the next session

Copy into a fresh session tomorrow (Dec 2):

```
Read BRIEF.md, EXPERIMENTS.md, AGENTS.md, CONTRACT.md, spec/evals.md, spec/tasks.md, and top entry of AGENT_LOG.md.
Check Kaggle LB ref=59212312 (Vimarsha E4B v6) public_score and total_bytes, check whether time remains before 2026-12-02 23:59 UTC for a final 31B v5 reroll, and guide Pushkar to manually select our 2 Final Submissions (1x best 31B + 1x best E4B) before deadline!
```

---

## Three things most likely to break

1. **DO NOT RELY ON KAGGLE AUTO-SELECT!** Auto-select picks top 2 Public LB scores (`0.15` + `0.13`, both 31B) and would **DROP our E4B entry**, forfeiting the \$10k Small Model Bonus! Manually check **1× best 31B + 1× best E4B** before `2026-12-02 23:59 UTC` (`Dec 3 05:29 AM IST`)!
2. **Pending submissions CANNOT be selected (`Topic 763529`):** Only `COMPLETE` submissions have Select checkboxes on Kaggle — do NOT assume a submission still running at `23:59 UTC` will count.
3. **Private repo until Dec 3:** Keep `Pushkar0997/sandhi` strictly private until AFTER `2026-12-02T23:59:00Z` (`INV-3`), then flip public under Apache 2.0 in M3.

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
- Anti-metric: single-draw LB spikes (noise ±3 tasks) · Real metric: verified unseen-repo generalization + clean final 2-slot selection + Private LB.
