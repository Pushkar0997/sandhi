# BRIEF — Sandhi (सन्धि)

*One page (<= 80 lines). Read in 3 minutes. Rewritten whenever state changes.*

**What this is:** Deterministic AST-grounded patch engine and local-first open-weight SWE agent runtime for Gemma 4 (2B–31B) — competing for the \$65k Main + \$10k Small Model prizes in Kaggle's Gemma 4 Developer Agent Competition and built to ship as an Apache 2.0 developer product.
**Repo:** `https://github.com/Pushkar0997/sandhi` (private during competition) · **Competition:** `https://www.kaggle.com/competitions/gemma-4-developer-agent`

---

## Where things stand

**Milestone:** M0 — Competition Bootstrap, Validator & Dual-Track Baselines (Deadline: 2026-12-02 23:59 UTC — 6 days left)
**Exit criteria:** Offline validator + deterministic AST skills green; 40-task holdout harness verified on Kaggle 4×L4; 2-draw Holdout-40 baselines logged; first verified 31B submission queued after human approval.
**Progress:** `M0-EVAL-01` proven live on Kaggle 4×L4 (`sanity3` v11/v12 passed); **both 2-draw Holdout-40 baselines (`M0-EVAL-02` & `M0-EVAL-03`) are currently `RUNNING` on Kaggle 4×L4** on branch `feat/m0-eval-01-holdout-harness`.
**Last done:** Fixed Google ADK kebab-case skill naming (`sandhi-core`, digest `0657e72e2feb`), hardened `validator.py` & live ATIF trace parsing (`2d0b42a`, CI green), verified 31B `sanity3` v12 = **2/3 solved (66.7%, 0 edit errors, `proj_120_h=9.3h`)** and E4B `sanity3` v11 = `0/3` (`0` harness errors, `66.1s/task`, `proj_120_h=2.45h`), and launched both 2-draw Holdout-40 notebooks.
**Next:** Collect finished `eval_summary.json`, `eval_results.csv`, `trace_diagnostics.json` from both Holdout-40 Kaggle runs, log verdicts in `spec/evals.md`, run independent `spec-verifier` before ticking `M0-EVAL-01`..`M0-EVAL-03`, and pause for human approval before Kaggle LB submission (`M0-SUB-01`).
**Active remote resources:**
- `pushkarkumar0997/sandhi-holdout40-e4b` v2 (`kernelId=147570365`, E4B `7a4fe54a041b`, `RUNNING`, ETA ~17:05 IST)
- `pushkarkumar0997/sandhi-holdout40-31b` v2 (`kernelId=147570354`, 31B `0657e72e2feb`, `RUNNING`, ETA ~21:00 IST)
- 0 Codespaces running; Kaggle GPU quota: `1.59h` used / `30h` weekly (`resets 2026-11-28 00:00 UTC`).

---

## Prompt for the next session

Copy into this chat (or a fresh session) once ready to resume:

```
Read BRIEF.md, AGENTS.md, CONTRACT.md, spec/evals.md, spec/tasks.md, and top entry of AGENT_LOG.md.
Continue on feat/m0-eval-01-holdout-harness:
- Check Kaggle MCP status & outputs for pushkarkumar0997/sandhi-holdout40-e4b (v2) and pushkarkumar0997/sandhi-holdout40-31b (v2).
- Download eval_summary.json, eval_results.csv, and trace_diagnostics.json once COMPLETE; log full 2-draw Holdout-40 baselines in spec/evals.md.
- Run independent spec-verifier before ticking M0-EVAL-01..M0-EVAL-03 in spec/tasks.md, update AGENT_LOG.md + BRIEF.md, verify quota/teardown, and STOP before submitting to Kaggle LB (M0-SUB-01).
```

---

## Three things most likely to break

1. **Kaggle MCP `save_notebook` bug (`Kaggle/kaggle-cli#1140`):** Silently drops all `*DataSources`. Always push notebooks via `python -m sandhi push-eval-nb` (uses `~/.kaggle/access_token` in memory — never print/log it) and monitor/download via Kaggle MCP.
2. **ADK skill frontmatter & submission hygiene:** Skill `name` must be lowercase kebab-case matching its folder (`sandhi-core`); always `{hints?}`, `submit_patch` only on final agent, scratch files in `/tmp/`. Always run `sandhi validate`.
3. **Daily LB waste & E4B edit failures:** Never submit without 2-draw Holdout-40 evidence & human approval; keep scorer-like `cp313` sandbox; watch E4B `edit_error_rate` and 31B skill utilization for M1/M2 ablations.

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
