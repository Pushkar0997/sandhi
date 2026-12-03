# plan.md — 6-Day Winning Sprint & Product Roadmap

Sequential. Do not burn a daily Kaggle submission (1/day max, 20–24h queue) until offline Holdout-40 evidence justifies it.

**Status:** M0–M2 competition sprint complete (`2026-12-03`); transitioning to **M3 (`sandhi run` + Apache 2.0 public release)** per [`docs/FINAL_REPORT.md`](../docs/FINAL_REPORT.md).
**Hard Competition Deadline:** `2026-12-02T23:59:00Z` (~6 daily submission slots total).
**Quota Window:** 15 real 4×L4 hours before `2026-11-28 00:00 UTC` reset + 15 real 4×L4 hours `2026-11-28` to `2026-12-02` = **30 real 4×L4 hours**.

---

## M0 — Bootstrap, Validator & Holdout-40 Eval Engine (Day 1: Nov 26) ⏱ 6h · cost \$0

Establish zero-defect packaging, deterministic AST skills, and a trustworthy 4×L4 evaluation loop so every later experiment is measured scientifically rather than by LB luck.

**Deliverables**
- Private repo `Pushkar0997/sandhi` + v3 spec system + `spec_lint --strict` + CI
- Offline validator & packager (`sandhi validate`, `sandhi pack`) enforcing all harness constraints
- Stdlib AST skills (`locate.py`, `verify_delta.py`) + initial 31B and E4B profiles
- Kaggle 4×L4 offline evaluation notebook (3-task sanity mode + fixed Holdout-40 stratified split)
- **Daily Submission #1 (Nov 26):** Validated 31B baseline submitted early to confirm end-to-end LB pipeline & lock an early tie-breaker timestamp

**Exit criteria**
- [ ] `spec_lint.py --strict`, `pytest -n 0`, and `sandhi validate` pass on both 31B and E4B profiles
- [ ] 3-task sanity run on Kaggle 4×L4 completes with 0 harness/tool-schema crashes
- [ ] Baseline Holdout-40 score recorded for 31B and E4B in `spec/evals.md`
- [ ] Submission #1 queued on Kaggle with `total_bytes` sanity-checked once complete

**Risk:** Queue delays (~20–24h) can block the next day's submission if submitted late in UTC day. Submit early each UTC day once validated.

---

## M1 — Track 1 Flagship (`31B`, \$65k Main Prize) Breakthrough (Days 2–4: Nov 27–29) ⏱ 16h · cost \$0

Push `gemma-4-31b-it-qat-w4a16-ct` reliably past the `0.24` ceiling (targeting `0.28–0.34+` on Public/Private LB) via controlled 2-draw Holdout-40 ablations on Kaggle 4×L4.

**Deliverables**
- **Ablation 1 (Skills vs Flat Surface):** Compare 31B pure flat 6-tool vs 31B + `sandhi-core` (`locate.py` + `verify_delta.py`) on Holdout-40 (2 draws each); keep only what wins by >= +2 tasks mean
- **Ablation 2 (Context & Recovery Architecture):** Test read-only `AgentTool` code-analyzer isolation (`skip_summarization: true`) + compact edit-failure recovery + targeted test-delta protocol (defeating the 65.7%/34.3% double-trap)
- **Ablation 3 (Test-Time Compute / Multi-Attempt Synthesis):** Test 2-stage `SequentialAgent` (Fast Solver → Diff/Delta Critic that only repairs syntax/empty/regression flaws without reverting valid spec-change patches) or `ParallelAgent` dual-hypothesis synthesis
- **Ablation 4 (Targeted Data/LoRA Check — conditional):** Only if harness ablations plateau below ~55% on Holdout-40, test a tightly-scoped rank-16 edit-precision LoRA trained on verified multi-file/edit-recovery traces
- **Daily Submissions #2 & #3 (Nov 27–28):** Submit winning 31B architecture(s); verify `total_bytes` & LB score

**Exit criteria**
- [ ] Best 31B candidate beats baseline Holdout-40 2-draw mean by >= +3 tasks with <= 5% empty patches
- [ ] Average per-task time fits safely inside 12h total scoring window (<= 4.5 min/task avg)
- [ ] At least one 31B submission scored >= `0.24` (target `0.26–0.32+`) on Public LB

---

## M2 — Track 2 Small Model (`E4B`, \$10k Bonus) + Final Dual-Track Selection (Days 5–6: Nov 30 – Dec 2) ⏱ 12h · cost \$0

Exploit E4B's 4× faster inference speed on 4×L4 to beat the `0.12` Small Model #1 bar (targeting `0.16–0.22+`) and lock both final submissions cleanly before Dec 2 23:59 UTC.

**Deliverables**
- **E4B Precision Harness:** Calibrated low-think (`thinking_budget: 0` vs `512` vs `768`, `max_output_tokens: 8192`, `include_thoughts: true`) + line-anchored edit reliability fixes (targeting E4B's 40% `edit_file` failure rate!)
- **E4B Test-Time Compute (`ParallelAgent` Best-of-2/3):** Because E4B averages ~90s/task, test parallel diverse candidates in `/tmp` + deterministic syntax/delta selection (bridging Pass@1 14% → Pass@5 22.8% gap!)
- **Daily Submissions #4, #5, #6 (Nov 29 – Dec 1):** Submit best E4B candidate + repeated/refined 31B candidate (avoid leaving last submit to final 24h queue cliff on Dec 2!)
- **Final Selection:** Select **Slot 1 = best mean 31B submission** and **Slot 2 = best mean E4B submission** on Kaggle before `2026-12-02 20:00 UTC`

**Exit criteria**
- [ ] E4B candidate beats E4B baseline on Holdout-40 (2 draws) and scores > `0.12` on Small Model LB
- [ ] Both Final Submission slots (1 × 31B + 1 × E4B) verified `COMPLETE`, non-zero `total_bytes`, and explicitly selected before deadline
- [ ] Reproducibility docs ready to satisfy Kaggle Winner Obligations (§2.8)

---

## M3 — Post-Competition Product Launch: Sandhi v1.0 (Dec 3+) ⏱ 2 weeks · cost \$0

Turn the battle-tested competition engine into an open-core sellable developer tool.

**Deliverables**
- Flip `Pushkar0997/sandhi` public under Apache 2.0 (compliant with Winner License)
- Add `sandhi run` CLI supporting local Ollama, vLLM, and OpenAI-compatible endpoints on arbitrary Python repos
- Package reusable skill packs (`sandhi-core`: AST graph locator, safe editor, test-delta verifier) + evaluation benchmark suite
- Publish technical writeup, architecture diagrams, and product landing page / enterprise air-gapped deployment guide

---

## Sequencing rules

- M0 blocks everything — never tune prompts blind without Holdout-40 running on 4×L4.
- Never schedule the last critical LB submission on Dec 2 afternoon (20–24h queue risk); aim to have both winning candidates submitted by Dec 1 UTC.
- Never start M3 product polish before Dec 2 23:59 UTC.

## Anti-goals for the current stage (M0–M2)

- Building a web UI, SaaS auth, or landing page before Dec 2
- Multi-language (JS/TS/Rust) AST parsers before Dec 2
- Training large RL/SFT pipelines before measuring what deterministic skills + budget/edit tuning + `ParallelAgent` achieve on Holdout-40
- Running vLLM or Docker containers on the local 8 GB laptop
