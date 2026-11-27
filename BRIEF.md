# BRIEF — Sandhi (सन्धि)

*One page (<= 80 lines). Read in 3 minutes. Rewritten whenever state changes.*

**What this is:** Deterministic AST-grounded patch engine and local-first open-weight SWE agent runtime for Gemma 4 (2B–31B) — competing as team **Vimarsha** for the \$65k Main + \$10k Small Model prizes in Kaggle's Gemma 4 Developer Agent Competition (Paper Track closed Nov 12) and built to ship as an Apache 2.0 developer product.
**Repo:** `https://github.com/Pushkar0997/sandhi` (private during competition) · **Competition:** `https://www.kaggle.com/competitions/gemma-4-developer-agent`

---

## Where things stand

**Milestone:** M0 (`M0-EVAL-01..03` `[x]`; `M0-SUB-01` scoring) → M1 (31B v2) & M2 (E4B v4) ready for Nov 28 `30h` quota reset (Deadline: 2026-12-02 23:59 UTC)
**Exit criteria:** Confirm `ref=58959615` LB score, upload Daily Submission #2 (E4B v2 `18.75%` after approval), then run M1 31B v2 & M2 E4B v4 Holdout-40 surges on fresh `30h` quota.
**Progress:** On branch `feat/m0-eval-01-holdout-harness`:
- **Daily LB Submit #1 SCORING (`Vimarsha`, `ref=58959615`, `2026-11-26T17:50Z`):** 31B Flagship (`0657e72e2feb`, Holdout-40 **`19.0±0.0/40 = 47.5%`**, `proj_120_h = 10.36h`).
- **Track 2 E4B v2 (`459798db7d0c`, CURRENT CHAMPION):** Holdout-40 **`7.5±1.5/40 = 18.75%`** (`+36.4%` vs v1, Pass@2 `25.0%`, `0` timeouts, `proj_120_h = 3.98h`). Ready in `dist/sandhi_e4b_v2_459798db7d0c.zip` for Nov 27 UTC!
- **Track 2 E4B v3 (`035c3f055edf`, Draw 1 COMPLETE):** **`7/40 (17.5%)`** — cut `edit_error_rate` **`51% → 38.0%`** & `exit_code=2` **`7.5% → 2.5%`**, doubled `fastapi` (`6.3% → 12.5%`, new solve `fastapi_14360`; E4B union now `12/40 = 30.0%`), but `git checkout -- .` doubled empty patches (`15%`). Keep v3's edit fallback, drop destructive revert in E4B v4!
**Next:** (1) Get Pushkar's go-ahead to upload Daily Submission #2 (`dist/sandhi_e4b_v2_459798db7d0c.zip`) before `Nov 28 05:30 AM IST`; (2) check `ref=58959615` score & `total_bytes`; (3) use remaining `1.38h` quota to `sanity3`-verify **31B v2** + **E4B v4** ahead of tomorrow's `30h` reset.
**Active remote resources:** none (0 active Kaggle GPU runs, 0 Codespaces; Kaggle GPU quota `28.62h / 30.0h` used — **`1.38h` remaining** before full `30h` reset `2026-11-28 00:00 UTC` / `05:30 AM IST`).

---

## Prompt for the next session

Copy into this chat (or a fresh session):

```
Read BRIEF.md, AGENTS.md, CONTRACT.md, spec/evals.md, spec/tasks.md, and top entry of AGENT_LOG.md.
Continue on feat/m0-eval-01-holdout-harness:
- Check Kaggle LB submission ref=58959615 (Vimarsha, 31B) Public LB score & total_bytes.
- Build & sanity3-verify M1 31B v2 (drop dead sandhi-core skills, cut 13.75% timeouts & 12.5% empty patches) and M2 E4B v4 (v2 speed + v3 /tmp/apply_fix.py edit fallback + safe /tmp/cand_a.patch Best-of-2 without destructive git checkout).
- Run 2-draw Holdout-40 on both right after the 2026-11-28 00:00 UTC 30h quota reset!
```

---

## Three things most likely to break

1. **Kaggle MCP `save_notebook` bug (`Kaggle/kaggle-cli#1140`):** Silently drops `*DataSources`. Always push eval notebooks via `python -m sandhi push-eval-nb` (uses `~/.kaggle/access_token` in memory — never print/log it) and monitor/download via Kaggle MCP.
2. **ADK validation & patch traps:** Skill `name` must be lowercase kebab-case matching folder (`sandhi-core`); never `..` in `!include`; `{hints?}`; `submit_patch` only on final step; `/tmp` scripts via `run_command` (NEVER `write_file`); NEVER run unguarded `git checkout -- .` without backup restore.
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
