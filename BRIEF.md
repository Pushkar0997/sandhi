# BRIEF — Sandhi (सन्धि)

*One page (<= 80 lines). Read in 3 minutes. Rewritten whenever state changes.*

**What this is:** Deterministic AST-grounded patch engine and local-first open-weight SWE agent runtime for Gemma 4 (2B–31B) — competing as team **Vimarsha** for the \$65k Main + \$10k Small Model prizes in Kaggle's Gemma 4 Developer Agent Competition and built to ship as an Apache 2.0 developer product.
**Repo:** `https://github.com/Pushkar0997/sandhi` (private during competition) · **Competition:** `https://www.kaggle.com/competitions/gemma-4-developer-agent`

---

## Where things stand

**Milestone:** M0 (`M0-EVAL-01..03` verified `[x]`; `M0-SUB-01` queued!) → entering M1 (31B) & M2 (E4B) (Deadline: 2026-12-02 23:59 UTC)
**Exit criteria:** Confirm `ref=58959615` LB score + `total_bytes` (~20–24h), submit E4B v2 for Nov 27 UTC slot, then run M1 31B & M2 E4B v3 surges after Nov 28 30h quota reset.
**Progress:** On branch `feat/m0-eval-01-holdout-harness`:
- **Daily LB Submit #1 LIVE (`Vimarsha`, `ref=58959615`, `2026-11-26T17:50:12Z`):** 31B Flagship (`0657e72e2feb`, Holdout-40 **`19.0±0.0/40 = 47.5%`**, `proj_120_h = 10.36h`, `0s` GPU spent).
- **Track 2 E4B v2 (`459798db7d0c`, PROMOTED):** Holdout-40 **`7.5±1.5/40 = 18.75%`** (`+2.0` tasks / `+36.4%` vs v1 `13.75%`, Pass@2 `25.0%`, `0` timeouts, `proj_120_h = 3.98h`). Packed & ready in `dist/sandhi_e4b_v2_459798db7d0c.zip` for Nov 27 UTC!
- **Track 2 E4B v3 (`8bfbe707219c`, READY TO TEST):** TDD `/tmp/repro.py` + `/tmp/apply_fix.py` JSON-escape fallback + fresh-context decision-gated verifier; validated (`0` errors) and QuickSaved as `pushkarkumar0997/sandhi-holdout40-e4b-v3` v1 (`147659954`).
**Next:** Tomorrow (Nov 27): (1) check `ref=58959615` LB score & `total_bytes`; (2) run `gemma4_e4b_edge_v3` `sanity3` + Draw 1 Holdout-40 using remaining `5.28h` quota before Nov 28 `05:30 AM IST` reset; (3) with Pushkar's go-ahead, submit Daily Submission #2 (`dist/sandhi_e4b_v2_459798db7d0c.zip`).
**Active remote resources:** none (0 active Kaggle GPU runs, 0 Codespaces, 0 background tasks; Kaggle GPU quota `24.72h / 30.0h` used — **`5.28h` remaining** before `2026-11-28 00:00 UTC` full 30h reset).

---

## Prompt for the next session

Copy into this chat (or a fresh session) tomorrow morning:

```
Read BRIEF.md, AGENTS.md, CONTRACT.md, spec/evals.md, spec/tasks.md, and top entry of AGENT_LOG.md.
Continue on feat/m0-eval-01-holdout-harness:
- Check Kaggle LB submission ref=58959615 (Vimarsha, 31B) status, Public LB score, and total_bytes (~80-110 KB expected vs ~3 KB crash).
- Dry-run submissions/gemma4_e4b_edge_v3 (digest 8bfbe707219c) on sanity3 (~0.5h quota) then Holdout-40 Draw 1 (~3.8h quota) within our 5.28h pre-reset quota.
- Ask Pushkar for go-ahead to submit Daily Submission #2 (Nov 27 UTC): dist/sandhi_e4b_v2_459798db7d0c.zip (18.75% 2-draw verified).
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
