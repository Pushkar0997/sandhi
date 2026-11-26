# BRIEF — Sandhi (सन्धि)

*One page (<= 80 lines). Read in 3 minutes. Rewritten whenever state changes.*

**What this is:** Deterministic AST-grounded patch engine and local-first open-weight SWE agent runtime for Gemma 4 (2B–31B) — competing for the \$65k Main + \$10k Small Model prizes in Kaggle's Gemma 4 Developer Agent Competition and built to ship as an Apache 2.0 developer product.
**Repo:** `https://github.com/Pushkar0997/sandhi` (private during competition) · **Competition:** `https://www.kaggle.com/competitions/gemma-4-developer-agent`

---

## Where things stand

**Milestone:** M0 — Competition Bootstrap, Validator & Dual-Track Baselines (Deadline: 2026-12-02 23:59 UTC — 6 days left)
**Exit criteria:** Offline validator + deterministic AST skills green; 40-task holdout harness running on Kaggle 4×L4; first verified 31B and E4B submissions queued cleanly.
**Progress:** 3 of 7 M0 tasks landed + `M0-EVAL-01` evaluator/notebook/REST-pusher built & tested (`15/15` unit tests, `spec_lint --strict` clean) on branch `feat/m0-eval-01-holdout-harness`.
**Last done:** `M0-EVAL-01` (code & notebooks ready) — Built deterministic Holdout-40 (`16 fastapi + 16 rich + 7 requests + 1 httpx` doubly-verified sound tasks), scorer-like Python 3.13 sandbox notebook generator (`sandhi build-eval-nb`), and Kaggle REST push workaround (`sandhi push-eval-nb`) for upstream Kaggle MCP bug `Kaggle/kaggle-cli#1140`.
**Next:** Unblock live 4×L4 push by setting `KAGGLE_API_TOKEN` (or `~/.kaggle/access_token`), run `sandhi push-eval-nb` for `sanity3` (~20m), then run 2-draw Holdout-40 (`M0-EVAL-02`/`M0-EVAL-03`) before requesting approval for Daily Submission #1.
**Active remote resources:** none (0 Codespaces running; `0s` Kaggle GPU spent — 30h GPU / 20h TPU remaining, resets 2026-11-28 00:00 UTC; private draft `pushkarkumar0997/sandhi-sanity3-eval` v9 QuickSaved cleanly).

---

## Prompt for the next session

Copy into any coding agent in a dedicated project window (`D:\coding_work\Artificial_Intelligence\sandhi`):

```
Read BRIEF.md, AGENTS.md, CONTRACT.md, spec/evals.md, spec/tasks.md, and top 3 entries of AGENT_LOG.md.
Continue on feat/m0-eval-01-holdout-harness (after KAGGLE_API_TOKEN or ~/.kaggle/access_token is configured):
- Push and run sanity3 via `python -m sandhi push-eval-nb` (internet OFF, NvidiaL4, private), monitor via Kaggle MCP, verify 0 harness/tool errors.
- Then push and run Holdout-40 (2 draws) for gemma4_31b_flagship and gemma4_e4b_edge (M0-EVAL-02 / M0-EVAL-03), record results in spec/evals.md, run spec-verifier, and stop before Kaggle LB submission.
```

---

## Three things most likely to break

1. **Kaggle MCP `save_notebook` bug (`Kaggle/kaggle-cli#1140`):** Silently drops all `*DataSources` (leaving `/kaggle/input` empty). Always push notebooks via `python -m sandhi push-eval-nb` (Kaggle REST `/api/v1/kernels/push`) and monitor/download outputs via Kaggle MCP.
2. **Daily submission waste & silent crashes:** Never submit without `sandhi validate` + 2-draw Holdout-40 delta >= +2 tasks; always use `{hints?}`, `submit_patch` only on final agent, scratch files in `/tmp/`.
3. **Plain subprocess sandbox false-negatives & E4B traps:** Plain `sandbox='subprocess'` grades only 52/129 gold patches — keep our scorer-like `cp313` wheel setup; keep E4B `thinking_budget` <= 768 and `include_thoughts: true`.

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
