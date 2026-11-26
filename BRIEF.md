# BRIEF — Sandhi (सन्धि)

*One page (<= 80 lines). Read in 3 minutes. Rewritten whenever state changes.*

**What this is:** Deterministic AST-grounded patch engine and local-first open-weight SWE agent runtime for Gemma 4 (2B–31B) — competing for the \$65k Main + \$10k Small Model prizes in Kaggle's Gemma 4 Developer Agent Competition and built to ship as an Apache 2.0 developer product.
**Repo:** `https://github.com/Pushkar0997/sandhi` (private during competition) · **Competition:** `https://www.kaggle.com/competitions/gemma-4-developer-agent`

---

## Where things stand

**Milestone:** M0 — Competition Bootstrap, Validator & Dual-Track Baselines (Deadline: 2026-12-02 23:59 UTC — 6 days left)
**Exit criteria:** Offline validator + deterministic AST skills green; 40-task holdout harness running on Kaggle 4×L4; first verified 31B and E4B submissions queued cleanly.
**Progress:** 3 of 7 M0 tasks landed (scaffold, intel dossier, offline validator + initial 31B/E4B profiles).
**Last done:** M0-CORE-01 / M0-VAL-01 / M0-SKL-01 — Repo bootstrap, offline Kaggle submission validator, and `sandhi_core` AST/verifier skill scripts.
**Next:** M0-EVAL-01 — Push Kaggle 4×L4 offline 40-task holdout evaluation notebook via Kaggle MCP and measure baseline mean across 2 draws before burning Daily Submission #1.
**Active remote resources:** none (0 Codespaces running; Kaggle GPU quota 30h GPU / 20h TPU remaining, resets 2026-11-28 00:00 UTC → 30 real 4×L4 hours total across sprint).

---

## Prompt for the next session

Copy into any coding agent in a dedicated project window (`D:\coding_work\Artificial_Intelligence\sandhi`):

```
Read AGENTS.md, CONTRACT.md, docs/COMPETITION_INTEL.md, spec/plan.md, spec/tasks.md, and top 3 entries of AGENT_LOG.md.
Execute M0-EVAL-01 autonomously on a feature branch:
- Respect AGENTS.md local 8 GB RAM caps (never run vLLM, Docker, or full SWE evals locally; use Kaggle 4xL4 via Kaggle MCP).
- Build and run the 40-task offline holdout evaluation notebook comparing our 31B flagship vs E4B edge profiles.
- Validate all submission bundles with `python -m sandhi validate` before packing.
- One atomic commit per task; run independent spec-verifier; update AGENT_LOG.md and BRIEF.md; stop before submitting to Kaggle LB.
```

---

## Three things most likely to break

1. **Daily submission waste (1/day limit + 20–24h queue):** Never submit without `sandhi validate` + a 2-draw 40-task holdout delta of at least +2 tasks (noise SD is ~1.5 tasks).
2. **Silent `0.00` or schema crashes:** Bare `{hints}` instead of `{hints?}` throws `KeyError` on hintless tasks; `submit_patch` on an early `SequentialAgent` step terminates later steps; scratch files in `/workspace` pollute `git diff`.
3. **E4B over-thinking & tool-wrapper regressions:** `thinking_budget=4096` hurts E4B by -37.5% and custom wrapped tool schemas spike JSON errors; always ablate skills vs flat 6-tool surface on 4×L4 holdout.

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

- Cost ceiling: \$0 extra spend (use included Kaggle 4×L4 quota, Student Pack Codespaces, GitHub Actions CI).
- Local PC limit: 8 GB RAM / 2C-4T / no GPU — control plane, validator & unit tests only; all vLLM/SWE runs on Kaggle 4×L4.
- Anti-metric (do not optimize): single-draw LB spikes (noise is ±3 tasks) · Real metric: 2-draw mean resolution rate on 40-task holdout + Private LB.
