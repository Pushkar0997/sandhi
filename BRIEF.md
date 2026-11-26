# BRIEF — Sandhi (सन्धि)

*One page (<= 80 lines). Read in 3 minutes. Rewritten whenever state changes.*

**What this is:** Deterministic AST-grounded patch engine and local-first open-weight SWE agent runtime for Gemma 4 (2B–31B) — competing for the \$65k Main + \$10k Small Model prizes in Kaggle's Gemma 4 Developer Agent Competition and built to ship as an Apache 2.0 developer product.
**Repo:** `https://github.com/Pushkar0997/sandhi` (private during competition) · **Competition:** `https://www.kaggle.com/competitions/gemma-4-developer-agent`

---

## Where things stand

**Milestone:** M0 (Holdout-40 Baselines) + early M2-E4B-01 ablation (Deadline: 2026-12-02 23:59 UTC — 6 days left)
**Exit criteria:** Offline validator + AST skills green; 2-draw Holdout-40 baselines logged for 31B & E4B; verified submission queued after human approval.
**Progress:** `M0-EVAL-01` & `M0-EVAL-03` have full live 4×L4 evidence; **`M0-EVAL-02` (31B Holdout-40) and `M2-E4B-01` (E4B v2 SequentialAgent Holdout-40) are currently `RUNNING`** on branch `feat/m0-eval-01-holdout-harness`.
**Last done:** E4B v1 Holdout-40 finished (`sandhi-holdout40-e4b` v2, `7a4fe54a041b`): **Draw 1 `6/40 (15.0%)`, Draw 2 `5/40 (12.5%)`, Mean `5.5±0.5/40 (13.75%)`, Pass@2 `8/40 (20.0%)`, `proj_120_h=2.98h`** (already beats Small Model LB #1 = `0.12`!). Forensic trace audit caught `51.97%` `edit_file` error rate & `71.2%` skipped `pytest`; built & sanity-verified 2-stage `SequentialAgent` **`gemma4_e4b_edge_v2`** (`459798db7d0c`, `1/3` on `sanity3` v13) and launched its 2-draw Holdout-40 run.
**Next:** Pull finished outputs for `sandhi-holdout40-31b` v2 & `sandhi-holdout40-e4b-v2` v2, record in `spec/evals.md`, run independent `spec-verifier` before ticking `M0-EVAL-01`..`M0-EVAL-03`, and pause for human approval before Kaggle LB Submission #1 (`M0-SUB-01`).
**Active remote resources:**
- `pushkarkumar0997/sandhi-holdout40-31b` v2 (`147570354`, 31B `0657e72e2feb`, `RUNNING`, ~4.4h elapsed, ETA ~21:00 IST)
- `pushkarkumar0997/sandhi-holdout40-e4b-v2` v2 (`147616373`, E4B v2 `459798db7d0c`, `RUNNING`, passed 3.5m boot, ETA ~23:00 IST)
- 0 Codespaces running; Kaggle GPU quota: `14.64h` used / `30.0h` weekly (`resets 2026-11-28 00:00 UTC`).

---

## Prompt for the next session

Copy into this chat (or a fresh session) once either Holdout-40 run completes:

```
Read BRIEF.md, AGENTS.md, CONTRACT.md, spec/evals.md, spec/tasks.md, and top entry of AGENT_LOG.md.
Continue on feat/m0-eval-01-holdout-harness:
- Check Kaggle MCP status & outputs for pushkarkumar0997/sandhi-holdout40-31b (v2) and pushkarkumar0997/sandhi-holdout40-e4b-v2 (v2).
- Download eval_summary.json, eval_results.csv, and trace_diagnostics.json; log full 2-draw Holdout-40 results in spec/evals.md.
- Run independent spec-verifier before ticking M0-EVAL-01..M0-EVAL-03 in spec/tasks.md, update AGENT_LOG.md + BRIEF.md, verify quota/teardown, and STOP before submitting to Kaggle LB (M0-SUB-01).
```

---

## Three things most likely to break

1. **Kaggle MCP `save_notebook` bug (`Kaggle/kaggle-cli#1140`):** Silently drops all `*DataSources`. Always push via `python -m sandhi push-eval-nb` (uses `~/.kaggle/access_token` in memory — never print/log it) and monitor/download via Kaggle MCP.
2. **ADK validation rules:** Skill `name` must be lowercase kebab-case matching folder (`sandhi-core`); never use `..` in `!include`; always `{hints?}`, `submit_patch` only on final `SequentialAgent` step; scratch files in `/tmp/`. Always run `sandhi validate`.
3. **Daily LB waste & E4B edit loops:** Never submit without 2-draw Holdout-40 evidence & human approval; keep scorer-like `cp313` sandbox; check `edit_error_rate` and `total_bytes` on every run.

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
