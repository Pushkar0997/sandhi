# tasks.md — Backlog

One task = one atomic commit. Tick checkboxes ONLY from an independent `spec-verifier` report.

Task ID format: `M<milestone>-<AREA>-<nn>`

---

## M0 — Bootstrap, Validator & Holdout-40 Eval Engine

### Core & Tooling
- [x] **M0-CORE-01** Scaffold `sandhi` repo with v3 spec system, competition intel dossier, and Hackathon index README
- [x] **M0-VAL-01** Implement offline Kaggle submission validator & packager in `src/sandhi/validator.py` and `src/sandhi/cli.py` with eval-tagged unit tests
- [x] **M0-SKL-01** Implement stdlib AST locator (`locate.py`), patch/delta verifier (`verify_delta.py`), and initial 31B & E4B submission profiles

### Offline Holdout & First Submission
- [ ] **M0-EVAL-01** Build Kaggle 4×L4 offline evaluation notebook (3-task sanity + stratified Holdout-40 split) and push via Kaggle MCP
- [ ] **M0-EVAL-02** Run 3-task sanity check + 2-draw Holdout-40 baseline for `gemma4_31b_flagship` and record verdicts in `spec/evals.md`
- [ ] **M0-EVAL-03** Run 3-task sanity check + 2-draw Holdout-40 baseline for `gemma4_e4b_edge` and record verdicts in `spec/evals.md`
- [ ] **M0-SUB-01** Pack and verify Daily Submission #1 (31B validated baseline) to confirm live LB pipeline and record early tie-breaker timestamp

---

## M1 — Track 1 Flagship (31B, \$65k Main Prize) Breakthrough

- [ ] **M1-ABL-01** A/B test 31B with `sandhi-core` ADK skills vs pure flat 6-tool surface on Holdout-40 (2 draws each) and analyze trace failure modes
- [ ] **M1-ARC-01** Implement and benchmark `AgentTool` read-only analyzer (`skip_summarization: true`) + structured edit-failure recovery protocol
- [ ] **M1-ARC-02** Implement and benchmark test-delta verification / 2-stage repair loop addressing the 65.7%/34.3% test double-trap
- [ ] **M1-SUB-01** Submit top Holdout-40 verified 31B architecture (Daily Submission #2/#3) and verify `total_bytes` + LB score

---

## M2 — Track 2 Small Model (E4B, \$10k Bonus) & Final Selection

- [ ] **M2-E4B-01** Ablate E4B thinking budget (`0` vs `512` vs `768`) + line-anchored edit recovery to cut E4B's 40% `edit_file` failure rate
- [ ] **M2-E4B-02** Implement and benchmark E4B `ParallelAgent` best-of-2/3 candidate synthesis + deterministic selector in `/tmp` on Holdout-40
- [ ] **M2-SUB-01** Submit winning E4B candidate for Small Model Bonus leaderboard and confirm appearance on daily Small Model LB notebook
- [ ] **M2-FIN-01** Complete final 2-slot selection (1 × 31B + 1 × E4B) and Winner Obligations reproducibility checklist before `2026-12-02 20:00 UTC`

---

## Backlog — unscheduled, do not start before Dec 3

- **M3-PROD-01** Add local vLLM/Ollama backend runner (`sandhi run`) for arbitrary local Python repositories
- **M3-PROD-02** Flip repository public under Apache 2.0 and publish launch writeup + benchmarks
- **M3-PROD-03** Add multi-language AST plugins (TypeScript/Go/Rust) and enterprise CI auto-remediation workflow
