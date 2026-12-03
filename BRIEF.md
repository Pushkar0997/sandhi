# BRIEF — Sandhi (सन्धि)

*One page (<= 80 lines). Read in 3 minutes. Rewritten whenever state changes.*

**What this is:** Deterministic AST-grounded patch engine and local-first open-weight SWE agent runtime for Gemma 4 (2B–31B) — built across Team **Vimarsha**'s 6-day Kaggle sprint (`$0` extra spend) and ready to transition into an Apache 2.0 developer product (M3).
**Repo:** `https://github.com/Pushkar0997/sandhi` (private; M3 public release gated on owner approval) · **Final Report:** `docs/FINAL_REPORT.md`

---

## Where things stand

**Milestone:** Competition deadline (`2026-12-02 23:59 UTC`) passed! Preliminary Private LB live; M0–M2 wrapped up and archived; ready to begin **M3 (`sandhi run` + Apache 2.0 release)**.
**Exit criteria:** Confirm final organizer verification of Private LB (pending `#1 Yurnero` `0.34` grader-exploit ruling under `Topics 764437/764490`) & Small Model Bonus standings, then kick off M3 (`M3-PROD-01..03`).
**Competition Final Outcome (7,238 teams, 535+ 4×L4 runs, 6 LB uploads, `$0` spend):**
- **Selected Slot 1 — Track 1 Main (\$65k): `ref=59144087` (`31B v5`, `1f958ed889d7`, `104.8 KB`)** → Public **`0.15` (`9/58`)** · Private **`0.13` (`8/58`)**. Matched `Topic 764415` (€4,500 / 26k-attempt LoRA) & `Topic 764453` (`T3`) on Private LB (`0.13`)!
- **Selected Slot 2 — Track 2 Small Model (\$10k): `ref=59050127` (`E4B v2`, `459798db7d0c`, `119.1 KB`)** → Public **`0.06` (`4/58`)** · Private **`0.06` (`4/58`)** (**`0.00` Public→Private drift**, `18.75%` H40, `0/80` timeouts).
- **Other Scored Runs:** `31B v3` (`ref=59112123`: `0.13 → 0.13`), `E4B v6` (`ref=59212312`: `0.05 → 0.03`), `31B v6` (`ref=59257779`: queued pre-cutoff, unscored).
**Next:** On Pushkar's explicit approval, flip `Pushkar0997/sandhi` public under Apache 2.0 (`M3-PROD-02`), build local Ollama/vLLM runner `sandhi run` (`M3-PROD-01`), and check final Kaggle standings after `#1` integrity review.
**Active remote resources:**
- **0 running Kaggle GPU notebooks**, 0 Codespaces, 0 background timers, 0 active LB runs consuming quota.
- Weekly Kaggle GPU quota used: `107,792.8s / 108,000s` (`29.94h / 30.0h`, resets `2026-12-05`).

---

## Prompt for the next session

Copy into a fresh session to start **M3 (Sandhi v1.0 Product)** or check post-review Kaggle standings:

```text
Read BRIEF.md, docs/FINAL_REPORT.md, AGENTS.md, CONTRACT.md, spec/tasks.md, and top entry of AGENT_LOG.md.
Check final Kaggle organizer ruling on Private LB & Small Model Bonus standings, and begin M3-PROD-01 (sandhi run local vLLM/Ollama backend runner) + M3-PROD-02 public release checklist upon owner approval.
```

---

## Three things most likely to break

1. **Repo visibility gate:** Keep `Pushkar0997/sandhi` private until Pushkar explicitly confirms flipping public (`M3-PROD-02`) and after auditing upstream attribution (`zbigniewkirchner` helper patterns).
2. **8 GB RAM / 2-core local limit:** Never run local vLLM or large Docker builds on the host laptop; test `sandhi run` against small quantized local endpoints or remote vLLM/CI.
3. **Never add AI authorship or secrets:** Keep commits solely under `Pushkar Kumar` (`INV-5` secret/data protections active).

---

## Where everything is

| Need | File |
|---|---|
| Final Competition & Engineering Report | `docs/FINAL_REPORT.md` |
| Complete scoreboard, architectures & 16 mistake postmortems | `EXPERIMENTS.md` |
| Unbreakable competition & product invariants | `CONTRACT.md` |
| Agent rules, autonomy & 8 GB PC / cloud routing | `AGENTS.md` |
| Session journal & compute ledger | `AGENT_LOG.md` |
| Architecture, sprint plan, backlog, evals & decisions | `spec/architecture.md`, `spec/plan.md`, `spec/tasks.md`, `spec/evals.md`, `spec/decisions.md` |

---

## Standing rules

- Cost ceiling: `$0` extra spend (local PC + Student Pack Codespaces + GitHub Actions CI + free Kaggle quota).
- Verification: `python scripts/spec_lint.py --strict` and `pytest tests/ -v` must stay green on every commit.
- Ground truth: cite only observed metrics, commits, and files; report negative/noisy results honestly.
