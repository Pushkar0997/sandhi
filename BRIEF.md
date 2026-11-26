# BRIEF — Sandhi (सन्धि)

*One page (<= 80 lines). Read in 3 minutes. Rewritten whenever state changes.*

**What this is:** Deterministic AST-grounded patch engine and local-first open-weight SWE agent runtime for Gemma 4 (2B–31B) — competing as team **Vimarhsa** for the \$65k Main + \$10k Small Model prizes in Kaggle's Gemma 4 Developer Agent Competition and built to ship as an Apache 2.0 developer product.
**Repo:** `https://github.com/Pushkar0997/sandhi` (private during competition) · **Competition:** `https://www.kaggle.com/competitions/gemma-4-developer-agent`

---

## Where things stand

**Milestone:** M0 (complete pending LB Submit #1) → entering M1 (31B Flagship) & M2 (E4B Small Model) (Deadline: 2026-12-02 23:59 UTC)
**Exit criteria:** Offline validator + Holdout-40 verified on Kaggle 4×L4; 2-draw baselines logged for 31B & E4B; Daily Submission #1 queued after human approval.
**Progress:** All 3 Holdout-40 2-draw runs (`240` runs, `0` harness crashes) **COMPLETE** on branch `feat/m0-eval-01-holdout-harness`:
- **31B Flagship (`0657e72e2feb`):** **`19.0 ± 0.0 / 40` (`47.5%`**, Draw 1 `19`, Draw 2 `19`, Pass@2 `21/40 = 52.5%`, `proj_120_h = 10.36h`, `skill_calls = 0`, `timeouts = 13.75%`, `empty = 12.5%`).
- **E4B v1 Baseline (`7a4fe54a041b`):** **`5.5 ± 0.5 / 40` (`13.75%`**, Pass@2 `8/40 = 20.0%`, `proj_120_h = 2.98h`).
- **E4B v2 `SequentialAgent` (`459798db7d0c`, PROMOTED):** **`7.5 ± 1.5 / 40` (`18.75%`**, Draw 1 `9`, Draw 2 `6`, **`+2.0` tasks / `+36.4%` vs v1**, Pass@2 `10/40 = 25.0%`, **`0` timeouts**, `proj_120_h = 3.98h`!).
**Last done:** Collected all Holdout-40 metrics, packed & validated both LB zips in `dist/`, updated `spec/evals.md`, awaiting independent `spec-verifier` and Pushkar's go-ahead for **Daily Submission #1 (Nov 26 UTC)**.
**Next:** Get human approval to upload Daily Submission #1 (31B `0657e72e2feb` tonight + E4B v2 `459798db7d0c` tomorrow, `0s` GPU quota!), then use remaining `5.28h` / fresh Nov 28 `30h` quota for M1 31B (drop unused skill schema + cut timeouts/empty patches) & M2 E4B `ParallelAgent` Best-of-2.
**Active remote resources:** none (0 active Kaggle GPU runs, 0 Codespaces; Kaggle GPU quota `24.72h` / `30.0h` used — `5.28h` left before full 30h reset at `2026-11-28 00:00 UTC`).

---

## Prompt for the next session

Copy into this chat (or a fresh session):

```
Read BRIEF.md, AGENTS.md, CONTRACT.md, spec/evals.md, spec/tasks.md, and top entry of AGENT_LOG.md.
Continue on feat/m0-eval-01-holdout-harness:
- Verify Daily Submission #1 status & total_bytes on Kaggle LB (Vimarhsa).
- After Nov 28 00:00 UTC quota reset (or using remaining 5.28h carefully), run M1 31B ablations (flat 6-tool + timeout/empty-patch rescue) and M2-E4B-02 (ParallelAgent Best-of-2 on top of E4B v2 18.75%!).
```

---

## Three things most likely to break

1. **Kaggle MCP `save_notebook` bug (`Kaggle/kaggle-cli#1140`):** Silently drops `*DataSources`. Always push eval notebooks via `python -m sandhi push-eval-nb` (uses `~/.kaggle/access_token` in memory — never print/log it) and monitor/download via Kaggle MCP.
2. **ADK validation rules:** Skill `name` must be lowercase kebab-case matching folder (`sandhi-core`); never use `..` in `!include`; always `{hints?}`, `submit_patch` only on final `SequentialAgent` step; scratch files in `/tmp/`. Always run `sandhi validate`.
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
