# BRIEF — Sandhi (सन्धि)

*One page (<= 80 lines). Read in 3 minutes. Rewritten whenever state changes.*

**What this is:** Deterministic AST-grounded patch engine and local-first open-weight SWE agent runtime for Gemma 4 (2B–31B) — competing as team **Vimarsha** for the \$65k Main + \$10k Small Model prizes in Kaggle's Gemma 4 Developer Agent Competition (deadline `2026-12-02 23:59 UTC`) and built to ship as an Apache 2.0 developer product.
**Repo:** `https://github.com/Pushkar0997/sandhi` (private during competition) · **Ledger:** `EXPERIMENTS.md`

---

## Where things stand

**Milestone:** **Track 1 Flagship `31B v3` LIVE IN LB SCORING (`ref=59112123`)**; Track 2 `E4B v2` scored cleanly (`ref=59050127` = `0.06`, `119 KB`). ~79h (~1 final cycle left after `59112123`) before `2026-12-02 23:59 UTC`!
**Exit criteria:** Confirm `ref=59112123` (`31B v3`) Public LB score + `total_bytes`, decide final Dec 1 submission (Cycle 2), and select both Final Submissions (`1× best 31B + 1× best E4B`) before `2026-12-02 20:00 UTC`.
**Progress:** Synced onto `main` & `feat/m0-eval-01-holdout-harness` (`EXPERIMENTS.md` logs 530+ live 4×L4 runs & 14 postmortems):
- **Track 1 Champion — LIVE ON LB (`ref=59112123`, `2026-11-29T16:15Z`, `PENDING`):** `dist/sandhi_31b_v3_50546dddc5a2.zip` (`50546dddc5a2`, `4,221 B`, pure LF). Holdout-40 **`51.25%`** (`20.5±0.5/40`, **`40.9%` non-`requests` unseen repos**, `5.06%` edit errs, `max_output_tokens=8192` immune to `M01`, zero graph tools immune to `M09`, `4.5m` cap worst-case `9.67h < 12h`).
- **Track 2 Scored (`ref=59050127`, `COMPLETE`, `0.06`, `total_bytes=119090`):** `E4B v2` (`459798db7d0c`) ran cleanly (~28h) with zero crashes/timeouts (`0.06` matches its `9.1%` non-`requests` H40 rate minus vLLM `M08` edit-parser & harness defects `M26/M28/M29`; Small Model LB #1 is `0.12`).
**Next:** Check `ref=59112123` (`31B v3`) score around **Nov 30 night / Dec 1 morning**; then decide Cycle 2 (either 31B refinement/reroll OR `M08`-immune shell-only E4B shot) and lock both final slots on Kaggle!
**Active remote resources:**
- **0 running Kaggle GPU notebooks**, 0 Codespaces, 0 background timers (`time_reserved = 0s`).
- Weekly Kaggle GPU quota: `105,423.7s / 108,000s` (`29.28h / 30.0h`, `42.9` GPU mins reserve, resets `2026-12-05`).
- Pending Kaggle LB submission: **`ref=59112123`** (`Vimarsha`, `31B v3`, queued `2026-11-29T16:15:39Z`).

---

## Prompt for the next session

Copy into a fresh session when `ref=59112123` finishes:

```
Read BRIEF.md, EXPERIMENTS.md, AGENTS.md, CONTRACT.md, spec/evals.md, spec/tasks.md, and top entry of AGENT_LOG.md.
Check Kaggle LB ref=59112123 (Vimarsha 31B v3) public_score and total_bytes. Decide our final Dec 1 submission slot (Cycle 2 — 31B improvement/reroll vs M08-immune E4B shot using our 42.9 GPU mins reserve for sanity3) and ensure both final submission slots (1x 31B + 1x E4B) are selected before 2026-12-02 20:00 UTC.
```

---

## Three things most likely to break

1. **Kaggle 12h LB timeout cliff & 28–35h queue:** Never exceed `max_time_minutes: 4.5–5.5` on 31B; NEVER leave our final submission un-queued past Dec 1 morning (you cannot select a pending submission!).
2. **Confirmed Kaggle harness defects (`Topic 762765`):** `M01` (keep `max_output_tokens <= 8192`), `M08` (vLLM `gemma4_tool_parser` fragments complex `edit_file` → provide `/tmp/apply_fix.py` shell fallback), `M09` (do NOT declare `get_code_subgraph`), `M14` (never edit `tests/` or runner configs).
3. **Final submission selection:** Explicitly select **1× best 31B + 1× best E4B** (max 2 final slots) on Kaggle before `2026-12-02 23:59 UTC` (`2026-12-03 05:29 IST`) — required to stay eligible for BOTH \$65k Main and \$10k Small Model prizes!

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
- Anti-metric: single-draw LB spikes (noise ±3 tasks) · Real metric: 2-draw Holdout-40 non-`requests` unseen-repo mean + `< 10h` worst-case runtime + Private LB.
