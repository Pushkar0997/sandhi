# BRIEF — Sandhi (सन्धि)

*One page (<= 80 lines). Read in 3 minutes. Rewritten whenever state changes.*

**What this is:** Deterministic AST-grounded patch engine and local-first open-weight SWE agent runtime for Gemma 4 (2B–31B) — competing as team **Vimarsha** for the \$65k Main + \$10k Small Model prizes in Kaggle's Gemma 4 Developer Agent Competition (Paper Track closed Nov 12) and built to ship as an Apache 2.0 developer product.
**Repo:** `https://github.com/Pushkar0997/sandhi` (private during competition) · **Competition:** `https://www.kaggle.com/competitions/gemma-4-developer-agent`

---

## Where things stand

**Milestone:** M1 (`31B v2`) & M2 (`E4B v4`) pre-validated for `2026-11-28 05:30 AM IST` `30h` quota reset (Deadline: 2026-12-02 23:59 UTC)
**Exit criteria:** Confirm `ref=58959615` LB score, immediately submit E4B v2 (`dist/sandhi_e4b_v2_459798db7d0c.zip`), then run 2-draw Holdout-40 on `31B v2` & `E4B v4` on fresh `30h` quota.
**Progress:** On branch `feat/m0-eval-01-holdout-harness`:
- **Daily LB Submit #1 PENDING (`Vimarsha`, `ref=58959615`, `2026-11-26T17:50Z`):** 31B v0 (`0657e72e2feb`, Holdout-40 **`19.0±0.0/40 = 47.5%`**). Kaggle allows max 1 pending submission at a time — E4B v2 (`dist/sandhi_e4b_v2_459798db7d0c.zip`, `18.75%`, `0` timeouts) is approved & queued to upload the instant `58959615` finishes!
- **New M1 Candidate `gemma4_31b_flagship_v2` (`1e17a518c719`):** Flat 6-tool (drops unused `sandhi-core`, `0/80` calls), `thinking_budget: 2048` (cuts 31B's 11 timeouts), `max_tool_calls: 44`, fixes **78 crashed `write_file(/tmp)` calls**!
- **New M2 Candidate `gemma4_e4b_edge_v4` (`7c5ed1535576`):** Hybrid of v2 speed (`18.75%`, `0` timeouts) + v3 `/tmp/apply_fix.py` edit fallback (`51% → 38%` edit errors) + non-destructive `/tmp/cand_a.patch` backup!
- **Combined `sanity3` v15 RUNNING** (`31B v2` + `E4B v4`, ~30m, using expiring `1.38h` quota); both Holdout-40 notebooks (`sandhi-holdout40-31b-v2`, `sandhi-holdout40-e4b-v4`) QuickSaved (`0s` GPU) ready for tomorrow's reset!
**Next:** Check `sanity3` v15 & `ref=58959615`; submit E4B v2 once `58959615` scores; after `05:30 AM IST` `30h` reset, launch 2-draw Holdout-40 on `31B v2` & `E4B v4`.
**Active remote resources:**
- `pushkarkumar0997/sandhi-sanity3-eval` v15 (`147552516`, `31B v2` + `E4B v4`, `RUNNING`, ETA ~00:22 IST)
- 0 Codespaces; Kaggle GPU quota `28.62h / 30.0h` used before v15 (resets to full `30.0h` at `2026-11-28 00:00 UTC` / `05:30 AM IST`).

---

## Prompt for the next session

Copy into this chat (or a fresh session) tomorrow morning:

```
Read BRIEF.md, AGENTS.md, CONTRACT.md, spec/evals.md, spec/tasks.md, and top entry of AGENT_LOG.md.
Continue on feat/m0-eval-01-holdout-harness:
- Check Kaggle LB submission ref=58959615 (Vimarsha, 31B) Public LB score & total_bytes. If finished, submit pre-approved dist/sandhi_e4b_v2_459798db7d0c.zip (E4B v2, 18.75%) immediately!
- Pull sandhi-sanity3-eval v15 (31B v2 + E4B v4) results & traces.
- Once 30h GPU quota resets (2026-11-28 00:00 UTC / 05:30 AM IST), launch 2-draw Holdout-40 on sandhi-holdout40-31b-v2 and sandhi-holdout40-e4b-v4!
```

---

## Three things most likely to break

1. **Kaggle MCP `save_notebook` bug (`Kaggle/kaggle-cli#1140`):** Silently drops `*DataSources`. Always push eval notebooks via `python -m sandhi push-eval-nb` (uses `~/.kaggle/access_token` in memory — never print/log it) and monitor/download via Kaggle MCP.
2. **ADK validation & patch traps:** Skill `name` lowercase kebab-case matching folder; never `..` in `!include`; `{hints?}`; `submit_patch` only on final step; `/tmp` scripts via `run_command` (NEVER `write_file` — caused 78 errors on 31B!); NEVER run unguarded `git checkout -- .`.
3. **Kaggle queue rule:** Max 1 pending LB submission at a time AND max 1/day (resets `05:30 AM IST`). Always verify `total_bytes` (`~80–110 KB` normal vs `~3 KB` silent crash) and get human approval before uploading new zips.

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
