# BRIEF — Sandhi (सन्धि)

*One page (<= 80 lines). Read in 3 minutes. Rewritten whenever state changes.*

**What this is:** Deterministic AST-grounded patch engine and local-first open-weight SWE agent runtime for Gemma 4 (2B–31B) — competing as team **Vimarsha** for the \$65k Main + \$10k Small Model prizes in Kaggle's Gemma 4 Developer Agent Competition (Paper Track closed Nov 12) and built to ship as an Apache 2.0 developer product.
**Repo:** `https://github.com/Pushkar0997/sandhi` (private during competition) · **Competition:** `https://www.kaggle.com/competitions/gemma-4-developer-agent`

---

## Where things stand

**Milestone:** M0 (`M0-EVAL-01..03` `[x]`; `M0-SUB-01` scoring) + M2 (`gemma4_e4b_edge_v3` Draw 1 running) (Deadline: 2026-12-02 23:59 UTC)
**Exit criteria:** Confirm `ref=58959615` LB score + `total_bytes`, evaluate E4B v3 Draw 1, submit Daily Submission #2 (Nov 27 UTC) after approval, then run M1 31B & M2 E4B surges after Nov 28 30h reset.
**Progress:** On branch `feat/m0-eval-01-holdout-harness`:
- **Daily LB Submit #1 SCORING (`Vimarsha`, `ref=58959615`, `2026-11-26T17:50Z`):** 31B Flagship (`0657e72e2feb`, Holdout-40 **`19.0±0.0/40 = 47.5%`**, `proj_120_h = 10.36h`).
- **Track 2 E4B v2 (`459798db7d0c`, PROMOTED):** Holdout-40 **`7.5±1.5/40 = 18.75%`** (`+2.0` / `+36.4%` vs v1 `13.75%`, Pass@2 `25.0%`, `0` timeouts, `proj_120_h = 3.98h`). Ready in `dist/sandhi_e4b_v2_459798db7d0c.zip`.
- **Track 2 E4B v3 (`035c3f055edf`, `RUNNING` Draw 1):** TDD `/tmp/repro.py` (`run_command` heredocs) + `/tmp/apply_fix.py` fallback + hardened Stage 2 repro gate (`sanity3` v14 cut `edit_error_rate` `66.7% → 37.5%`, `proj_120_h = 4.65h`).
**Next:** When back: (1) check `ref=58959615` Public LB score & `total_bytes`; (2) pull `sandhi-holdout40-e4b-v3` v2 Draw 1 results; (3) ask Pushkar for go-ahead on Daily Submission #2 (`Nov 27 UTC`, before `Nov 28 05:30 AM IST`).
**Active remote resources:**
- `pushkarkumar0997/sandhi-holdout40-e4b-v3` v2 (`147659954`, E4B v3 `035c3f055edf`, 40 tasks × 1 draw, `RUNNING`, ETA ~11:30 IST)
- 0 Codespaces, 0 local polling; Kaggle GPU quota: `25.20h / 30.0h` used before v2 launch (`4.79h` remaining; full `30h` reset `2026-11-28 00:00 UTC` / `05:30 AM IST`).

---

## Prompt for the next session

Copy into this chat (or a fresh session) when back:

```
Read BRIEF.md, AGENTS.md, CONTRACT.md, spec/evals.md, spec/tasks.md, and top entry of AGENT_LOG.md.
Continue on feat/m0-eval-01-holdout-harness:
- Check Kaggle LB submission ref=58959615 (Vimarsha, 31B) Public LB score & total_bytes (~80-110 KB expected vs ~3 KB crash).
- Check & download pushkarkumar0997/sandhi-holdout40-e4b-v3 v2 Draw 1 results (eval_summary.json, eval_results.csv, trace_diagnostics.json) and compare vs E4B v2 (18.75%).
- Ask Pushkar for go-ahead on Daily Submission #2 (Nov 27 UTC: dist/sandhi_e4b_v2_459798db7d0c.zip) and prepare M1 31B & M2 E4B plans for the Nov 28 05:30 AM IST 30h quota reset.
```

---

## Three things most likely to break

1. **Kaggle MCP `save_notebook` bug (`Kaggle/kaggle-cli#1140`):** Silently drops `*DataSources`. Always push eval notebooks via `python -m sandhi push-eval-nb` (uses `~/.kaggle/access_token` in memory — never print/log it) and monitor/download via Kaggle MCP.
2. **ADK validation rules:** Skill `name` must be lowercase kebab-case matching folder (`sandhi-core`); never use `..` in `!include`; always `{hints?}`, `submit_patch` only on final `SequentialAgent` step; scratch files in `/tmp/` via `run_command` (NEVER `write_file`). Always run `sandhi validate`.
3. **Daily LB waste & silent crashes:** Max 1 LB submit/day (~20–24h queue). Check `total_bytes` (`~80–110 KB` normal vs `~3 KB` silent crash); never skip `sandhi validate` + Holdout-40 evidence + human approval.

---

## Where everything is

| Need | File |
|---|---|
| Unbreakable competition & product invariants | `CONTRACT.md` |
| Agent rules, autonomy & 8 GB PC / cloud routing | `AGENTS.md` |
| Session journal & compute ledger | `AGENT_LOG.md` |
| Full competition rules, LB & forum findings | `docs/COMPETITION_INTEL.md`, `docs/HARNESS_REFERENCE.md` |
| Product vision, architecture & compute topology | `spec/product.md`, `spec/architecture.md` |
| 6-day sprint milestones & task backlog | `spec/plan.md`, `spec/tasks.md` |
| Evals, verdicts, smoke checklist & decisions | `spec/evals.md`, `spec/smoke.md`, `spec/decisions.md` |

---

## Standing rules

- Cost ceiling: \$0 extra spend (included Kaggle 4×L4 quota, Student Pack Codespaces, GitHub Actions CI).
- Local PC limit: 8 GB RAM / 2C-4T / no GPU — control plane, validator & unit tests only; all vLLM/SWE runs on Kaggle 4×L4 (`enableInternet=False`, private).
- Anti-metric: single-draw LB spikes (noise ±3 tasks) · Real metric: 2-draw Holdout-40 mean + Private LB.
