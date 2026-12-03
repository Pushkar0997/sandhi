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
- [x] **M0-EVAL-01** Build Kaggle 4×L4 offline evaluation notebook (3-task sanity + stratified Holdout-40 split) and push via Kaggle MCP
- [x] **M0-EVAL-02** Run 3-task sanity check + 2-draw Holdout-40 baseline for `gemma4_31b_flagship` and record verdicts in `spec/evals.md`
- [x] **M0-EVAL-03** Run 3-task sanity check + 2-draw Holdout-40 baseline for `gemma4_e4b_edge` and record verdicts in `spec/evals.md`
- [ ] **M0-SUB-01** *(SUPERSEDED)* Daily Submission #1 (`31B v0`, `ref=58959615`) timed out at 12h (`total_bytes=0`); pipeline goal fulfilled later by `31B v3` (`ref=59112123`, `0.13`) and `31B v5` (`ref=59144087`, `0.15` Pub / `0.13` Priv)

---

## M1 — Track 1 Flagship (31B, \$65k Main Prize) Breakthrough

- [ ] **M1-ABL-01** *(PARTIAL)* `31B v0` + `sandhi-core` ran 2-draw Holdout-40 (`47.5%`, `skill_calls=0/80`); flat 6-tool `31B v2` ran `sanity3` only (`2/3`), while lean 6-tool `31B v5` swept `sanity3` `3/3` and hit `0.15`/`0.13` LB
- [ ] **M1-ARC-01** *(SUPERSEDED)* `AgentTool` (`skip_summarization: true`) replaced by 2-stage `SequentialAgent` (`include_contents: none`, `31B v3` `51.25%` H40) + `/tmp/apply_fix.py` heredoc recovery
- [x] **M1-ARC-02** Implement and benchmark test-delta verification / 2-stage repair loop addressing the 65.7%/34.3% test double-trap (`31B v3` `51.25%` H40, `31B v4` rejected at `42.5%`, `31B v5` `0.15`/`0.13` LB)
- [x] **M1-SUB-01** Submit top 31B architectures (`ref=59112123` `0.13`/`0.13`, `ref=59144087` `0.15` Pub / `0.13` Priv with `total_bytes=104,762`)

---

## M2 — Track 2 Small Model (E4B, \$10k Bonus) & Final Selection

- [ ] **M2-E4B-01** *(PARTIAL)* `/tmp/apply_fix.py` + `nl -ba` cut E4B edit errors (`51.97% → 37.96%` `v3` D1 / `39.13%` `v4` H40); `think=0` falsified on `v5` `sanity3` (`0/3`), without an isolated 3-way `0/512/768` Holdout-40 sweep
- [ ] **M2-E4B-02** *(SUPERSEDED)* `ParallelAgent` rejected (`D-007`) due to Container A `/workspace` races; replaced by `SequentialAgent` + `/tmp/cand_*.patch` (`E4B v5` unrun on H40, superseded by `E4B v6`)
- [x] **M2-SUB-01** Submit winning E4B candidate (`E4B v2`, `ref=59050127`, `0.06` Public / `0.06` Private, `119,090 B`) for Small Model Bonus leaderboard
- [ ] **M2-FIN-01** *(PARTIAL)* Final 2-slot selection verified locked (`ref=59144087` `31B v5` + `ref=59050127` `E4B v2`); Winner Obligations awaiting M3 public repo flip, `zbigniewkirchner` attribution check, and organizer Small Model Private standings refresh

---

## Backlog — unscheduled, do not start before Dec 3

- **M3-PROD-01** Add local vLLM/Ollama backend runner (`sandhi run`) for arbitrary local Python repositories
- **M3-PROD-02** Flip repository public under Apache 2.0 and publish launch writeup + benchmarks
- **M3-PROD-03** Add multi-language AST plugins (TypeScript/Go/Rust) and enterprise CI auto-remediation workflow
