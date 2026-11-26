# AGENT_LOG

Append-only. **Newest entry at the top.** Never edit past entries — append corrections as new ones.

Every session writes an entry, including failed sessions. `Compute / remote resources` and `Noticed, did not fix` may not be empty without a reason.

---

## 2026-11-26 — Gemini 4 Neon / Antigravity — M0

**Milestone:** M0 — Competition Bootstrap, Validator & Dual-Track Baselines
**Mode:** bootstrap (initial repo setup + full competition intelligence capture)
**Tasks attempted:** M0-CORE-01, M0-VAL-01, M0-SKL-01
**Landed:**
- M0-CORE-01 — Captured full competition rules, prizes (\$65k Main + \$10k Small Model Bonus), leaderboard standings (Main #1 = `0.24`, Small Model #1 = `0.12`), official `HARNESS_README.md`, and key forum empirical findings (`761941`, `760014`, `761004`, `745998`, `760471`, `751104`, `748287`) into `docs/COMPETITION_INTEL.md` and `docs/HARNESS_REFERENCE.md`; bootstrapped `spec-driven-development` v3 files, enforcement hooks, and `D:\coding_work\Hackathons\Google_Gemma4_Kaggle_Developer_Agent\README.md`.
- M0-VAL-01 — Implemented offline Kaggle submission validator & packager (`src/sandhi/validator.py`, `src/sandhi/cli.py`) enforcing `INV-1`..`INV-6` with unit tests in `tests/test_validator_and_skills.py`.
- M0-SKL-01 — Built initial Dual-Track profiles (`submissions/gemma4_31b_flagship/` with `sandhi_core` stdlib AST `locate.py` + `verify_delta.py` skill scripts; `submissions/gemma4_e4b_edge/` with calibrated low-think `768` + `8192` output channel) ready for 4×L4 holdout ablation.
**Did not land:** M0-EVAL-01 (Kaggle 4×L4 40-task holdout evaluation notebook — intentionally left as first task for the dedicated project chat).
**Compute / remote resources:** Local PC lightweight only (validation & unit tests < 5s); 0 Codespaces created/running; 0s Kaggle GPU quota spent (30h GPU / 20h TPU remaining before 2026-11-28 reset).
**Blockers:** None.
**Noticed, did not fix:** `submissions/gemma4_31b_flagship/` attaches `sandhi_core` ADK skill scripts, while Topic 760014 warns that extra tool schemas can sometimes increase tool-call errors on smaller models — must A/B test 31B with `sandhi_core` vs pure flat 6-tool baseline on Holdout-40 before submitting (tracked in M1-ABL-01). Also E4B `ParallelAgent` best-of-2 candidate synthesis is not wired yet (tracked in M2-E4B-01).
**Spec changes:** Created full initial spec set (`BRIEF.md`, `CONTRACT.md`, `AGENTS.md`, `spec/*.md`).
**Next action:** Move `D:\coding_work\Artificial_Intelligence\sandhi` into a dedicated Antigravity Local Project and execute `M0-EVAL-01` (build & run 3-task sanity + 40-task holdout evaluation notebook on Kaggle 4×L4 via Kaggle MCP).
