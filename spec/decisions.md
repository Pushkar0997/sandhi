# decisions.md — Architectural & Strategic Decision Log

---

## D-001 — Dual-Track Strategy (31B Main + E4B Small Model Bonus)

**Status:** decided (2026-11-26)
**Decision:** Allocate our 2 Kaggle Final Submission slots as Slot 1 = `gemma-4-31b-it-qat-w4a16-ct` (\$65k Main Track) and Slot 2 = `gemma-4-e4b-it-qat-w4a16-ct` (\$10k Small Model Bonus, cross-track eligible).
**Rationale:** Current Public LB #1 is only `0.24` (18-way tie on 31B) and Small Model LB #1 is only `0.12` (2-way tie on E4B). Because we get 2 final submission slots and share the same core harness/eval pipeline, competing seriously in both maximizes expected prize value (\$75k addressable) while testing both flagship and edge regimes for the Sandhi product.
**Rejected:**
- *31B-only (both final slots on 31B):* Forfeits the \$10k Small Model Bonus where the winning bar (`> 0.12`, ~8/58 tasks) is unusually reachable with test-time compute (`ParallelAgent`) and edit-precision improvements.
- *E2B instead of E4B:* Topic 760014 measured E2B zero-think at 4.4% vs E4B at 14.0% (3× weaker) with identical Small Model prize eligibility.
**Revisit if:** Holdout-40 shows E4B cannot beat `0.12` while two distinct 31B architectures have high complementary variance on Private LB.

---

## D-002 — Zero-Dependency Python 3.13 Stdlib Skills (`sandhi-core`) Over External Graph Libraries

**Status:** decided (2026-11-26)
**Decision:** Build our deterministic code-navigation (`locate.py`) and pre-submit verification (`verify_delta.py`) skill scripts strictly on Python 3.13 stdlib (`ast`, `re`, `json`, `subprocess`, `py_compile`), and A/B test them against a pure flat 6-tool baseline on Holdout-40.
**Rationale:** Container A is offline (`network_mode="none"`), built-in graph tools miss `async def` on public repos and require exact symbol IDs, and E4B/31B waste turns wandering or making syntax/protected-file mistakes. Stdlib AST runs in < 1s with zero dependencies and directly powers Sandhi's reusable product core.
**Rejected:**
- *Relying only on built-in `get_code_neighbors` / `search_similar_code`:* Public notebooks report they frequently return empty results unless exact qualified IDs are guessed.
- *Wrapping `edit_file` or `read_file` inside custom nested tools:* Topic 760014 proved nested tool wrappers spike argument JSON errors 1→29 on small models.
**Revisit if:** `M1-ABL-01` Holdout-40 shows `run_skill_script` invocation overhead hurts 31B or E4B solve rate compared to invoking the script via `run_command` or using a flat 6-tool surface.

---

## D-003 — Harness + Test-Time Compute First; Conditional LoRA Only With Proven Holdout Gain

**Status:** decided (2026-11-26)
**Decision:** Prioritize deterministic navigation/verification, budget/thinking calibration, and `ParallelAgent`/2-stage repair before attempting any LoRA fine-tuning during this 6-day sprint.
**Rationale:** Japan Open Data Lab's 1,800-trial post-mortem (Topic 760014) demonstrated that naive 31B→E4B LoRA SFT/DPO distillation scored *worse* than raw base E4B (12.9 vs 14–16/114), while Pass@5 reached 22.8% (showing selection/edit-execution is the real bottleneck, not missing raw weights). With only 6 days and 30 real 4×L4 hours, harness + test-time compute yields faster, lower-risk gains.
**Rejected:**
- *Day-1 LoRA fine-tuning before holdout baseline:* Consumes most of the 4×L4 quota with high risk of overfitting to the 4 public OSS repos and hurting private-repo generalization.
**Revisit if:** M1 harness + test-time compute ablations finish with >= 10 real 4×L4 hours remaining and trace analysis reveals a crisp, high-frequency edit-formatting failure fixable via tiny rejection-sampled LoRA.

---

## D-004 — Private GitHub Repo During Competition; Apache 2.0 License Ready for Day-After Launch

**Status:** decided (2026-11-26)
**Decision:** Host `Pushkar0997/sandhi` as a **private** GitHub repository until after `2026-12-02T23:59:00Z`, licensed under Apache 2.0 from commit 1.
**Rationale:** Kaggle Foundational Rules §3.6a prohibit private sharing across teams and require any public competition code to be posted on Kaggle forums; keeping it private protects competitive advantage during the sprint while Apache 2.0 satisfies Kaggle's Winner License (§2.5) and enables clean open-core commercial reuse afterward.
**Rejected:**
- *Public repo during competition:* Leaks winning prompts/skills to 6,787 teams and triggers forum disclosure requirements.
- *Proprietary / non-commercial license:* Violates Kaggle Winner License rules (disqualification risk).
**Revisit if:** After `2026-12-02T23:59:00Z` (flip public for M3 product launch & winner verification).

---

## D-005 — Local 8 GB PC as Control Plane Only; All Heavy Evals on Kaggle 4×L4

**Status:** decided (2026-11-26)
**Decision:** Run only spec lint, offline submission validation, and unit tests (< 5s, serial) locally; offload all vLLM/SWE-bench runs to Kaggle 4×L4 notebooks (internet disabled) and heavy Linux CPU checks to GitHub Actions / Codespaces.
**Rationale:** Local host has 7.77 GB RAM, 2 CPU cores, and no discrete GPU — running Docker SWE sandboxes or vLLM locally is physically impossible and risks freezing the machine mid-sprint.
**Rejected:**
- *Local Docker SWE-bench sandbox on Windows 8 GB laptop:* Guaranteed swap thrashing and OOM crashes.
**Revisit if:** Local hardware is upgraded to >= 32 GB RAM + discrete GPU.

---

## D-006 — Timeout-Proof 31B Budget Ceiling (`max_time_minutes <= 4.5`, `thinking_budget = 1024`)

**Status:** decided (2026-11-28)
**Decision:** Cap all Track 1 (`31B`) submission candidates at `max_time_minutes: 4.5`, `thinking_budget: 1024–1280`, `timeout_seconds: 120`, and require Holdout-40 projected 150-task runtime strictly `< 8.5 hours` before any Kaggle LB upload.
**Rationale:** Daily LB Submission #1 (`ref=58959615`, `31B v0`, `303.3s/task` = `10.36h` @ 120 tasks, `12.89h` @ 150 tasks) failed with Kaggle `Notebook Timeout` (no partial scoring). Empirical 1,350-run data (Topic 762144) confirmed `thinking_budget=1024` matches `4096` accuracy (`48/150` vs `48/150`) while slashing latency and raising explicit submissions.
**Rejected:**
- *Submitting any 31B config with `mean_s > 240s` (`> 10h` @ 150 tasks):* Unacceptable risk of burning a 25–35h submission queue slot on a 12h timeout.
**Revisit if:** Kaggle officially confirms partial scoring or a smaller hidden split (`<= 100` tasks).

---

## D-007 — Sequential Fresh-Context (`include_contents: none`) & `/tmp/cand_*.patch` Over `ParallelAgent`

**Status:** decided (2026-11-28)
**Decision:** Use `SequentialAgent` with `include_contents: none` on verifier/auditor/judge stages and non-destructive `/tmp/cand_a.patch` + `/tmp/cand_b.patch` artifacts (instead of `ParallelAgent`) for multi-stage verification and Best-of-2 synthesis.
**Rationale:** All ADK branches inside Container A share a single `/workspace` filesystem, so concurrent `ParallelAgent` editing corrupts repo state. Fresh-context `SequentialAgent` cleanly eliminates ADK context-compaction drift (`14,336` token threshold), boosted E4B Holdout-40 by `+36.4%` (`v2`), and delivered our first `3/3 (100%)` 31B `sanity3` sweep (`v3`), while `/tmp/cand_a.patch` prevents the empty-patch regressions caused by unguarded `git checkout -- .` in `E4B v3`.
**Rejected:**
- *Concurrent `ParallelAgent` editing:* Filesystem race conditions inside Container A.
- *Unguarded `git checkout -- .` before repair:* Doubled E4B empty patches (`7.5% → 15.0%`).
**Revisit if:** Harness ever provides isolated per-branch sandbox containers.
