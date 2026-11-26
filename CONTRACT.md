# CONTRACT — Sandhi (सन्धि)

**The correctness core. An agent that reads only this file must not be able to break a Kaggle submission or violate competition rules.**

Precedence: this file outranks every other document. If any task conflicts with this file, stop and flag it.

---

## Invariants

### INV-1 — Strict Kaggle submission schema & single-model compliance
**Rule:** Every packed `submission.zip` must contain exactly one root config (`agent.yaml`), declare exactly ONE permitted base model (`gemma-4-31b-it-qat-w4a16-ct`, `gemma-4-12b-it-qat-w4a16-ct`, `gemma-4-e4b-it-qat-w4a16-ct`, or `gemma-4-e2b-it-qat-w4a16-ct`) across root and all subagents, contain only permitted extensions (`.yaml`, `.yml`, `.md`, `.txt`, `.py`, `.json`, `.safetensors`), resolve every `!include` without `..` traversal or symlinks, stay strictly under `3,221,225,472` bytes (3 GiB) unpacked, and keep `max_output_tokens <= 32768` and `thinking_budget <= 32768`.
**Why:** Any schema violation causes an immediate `ParticipantVisibleError` or silent failure, burning 1 of at most 6 remaining daily submissions and 20–24 hours of queue time.
**Violated by:** Mixing 31B and E4B subagents, leaving `.bin`/`.pyc` files inside a submission folder, typos in `!include` paths, or setting `thinking_budget > 32768`.
**Detected by:** `INV-1-T` in `tests/test_validator_and_skills.py` and `python -m sandhi validate <dir>`.

### INV-2 — Safe ADK state templating and harness termination hygiene
**Rule:** Prompt files must always use `{hints?}` (optional) rather than bare `{hints}`; in any `SequentialAgent`, only the final agent may hold `submit_patch`; every prompt must direct scratch scripts to `/tmp` (never `/workspace`) and forbid modifying `pytest.ini`, `conftest.py`, or any test file (`tests/`, `test_*.py`, `*_test.py`).
**Why:** Bare `{hints}` raises `KeyError` on tasks without hints; calling `submit_patch` in an early subagent terminates subsequent agents; untracked files in `/workspace` pollute `git add -N . && git diff HEAD`; test/config edits are stripped and reset during Phase 2 grading.
**Violated by:** Copying `{hints}` from `HARNESS_README.md` without the `?`, giving `submit_patch` to an analyzer subagent, or writing `/workspace/repro.py`.
**Detected by:** `INV-2-T` in `tests/test_validator_and_skills.py` and `sandhi.validator`.

### INV-3 — Deterministic skill scripts must be zero-dependency, read-safe, and bounded
**Rule:** Every Python script shipped in `skills/*/scripts/*.py` must run strictly on Python 3.13 stdlib (zero external pip installs — Container A is air-gapped with `network_mode="none"`), complete in under 5 seconds on typical repos, cap stdout under `4,500` characters (below the harness `5,000`-char truncation ceiling), handle `async def` AST nodes cleanly, and never modify protected test/config files.
**Why:** Container A has no internet (`network_mode="none"`), truncates stdout at 5,000 chars, and penalizes slow commands against the 8-minute per-task budget.
**Violated by:** Importing non-stdlib packages (`networkx`, `tree_sitter`, `rich`), printing unbounded file dumps, or ignoring `ast.AsyncFunctionDef`.
**Detected by:** `INV-3-T` in `tests/test_validator_and_skills.py`.

### INV-4 — Statistical holdout discipline before burning a daily submission
**Rule:** Because `temperature=0.0` is non-deterministic under vLLM continuous batching (SD ~1.5 tasks; single-draw LB noise ±3 tasks) and only 1 submission/day is permitted, no config change is considered an improvement unless evaluated on a fixed >= 40-task holdout across >= 2 draws (or verified fix of an unambiguous bug/failure mode) and passes `sandhi validate`.
**Why:** Chasing ±1-task single-draw noise wastes precious daily submission slots and overfits to random sampling luck.
**Violated by:** Uploading untested prompt tweaks directly to the Kaggle LB or judging a config from 1 run of 10 tasks.
**Detected by:** `INV-4-T` (eval log / smoke checklist verification in `spec/evals.md` and `spec/smoke.md`).

### INV-5 — Competition privacy, zero data redistribution, and zero secrets in git
**Rule:** This repository remains **private** on GitHub until after the December 2, 2026 23:59 UTC deadline (Kaggle Foundational Rules §3.6a). Never commit competition data (`tasks.jsonl`, `snapshots/`, `graphs/`, `embeddings/`, `wheels/`), real API tokens (`KGAT_*`, `gho_*`, `.env`), or private LoRA checkpoints into git.
**Why:** Publicly sharing competition code without Kaggle forum disclosure or leaking competition data violates Kaggle rules and risks disqualification; committed secrets are permanently compromised.
**Detected by:** `INV-5-T` (`.gitignore` coverage test + `protect-contract.sh` + git history check).

### INV-6 — Dual-track final selection & Apache 2.0 commercial reusability
**Rule:** Both competition tracks remain first-class: Track 1 (`gemma-4-31b-it-qat-w4a16-ct`) targets the \$65k Main Leaderboard and Track 2 (`gemma-4-e4b-it-qat-w4a16-ct`) targets the \$10k Small Model Bonus Prize (requiring explicit selection as one of the 2 final submissions). All code and dependencies must stay Apache 2.0 / OSI permissive-compatible for both Kaggle Winner License compliance and commercial product reuse.
**Why:** Missing either final slot forfeits up to \$65k or \$10k; GPL/non-commercial dependencies disqualify winners and block commercial reuse of Sandhi.
**Detected by:** `INV-6-T` in `tests/test_validator_and_skills.py` (validates both profiles exist with distinct allowed track models and Apache 2.0 metadata).

---

## Pinned conventions

| Concern | Decision |
|---|---|
| Repo / Product Name | `Sandhi` (`sandhi` CLI & Python package, Apache 2.0) |
| Python runtime | Python `3.13` (matches Kaggle `Dockerfile.sandbox`) |
| Permitted models | `gemma-4-31b-it-qat-w4a16-ct`, `gemma-4-12b-it-qat-w4a16-ct`, `gemma-4-e4b-it-qat-w4a16-ct`, `gemma-4-e2b-it-qat-w4a16-ct` |
| Protected paths (never edit in patches) | `test_*.py`, `*_test.py`, `tests/**`, `test/**`, `testing/**`, `conftest.py`, `pytest.ini`, `pyproject.toml`, `tox.ini`, `setup.cfg`, `sitecustomize.py`, `usercustomize.py`, `_swegemma_stubs.py`, `*.pth` |
| Scratch path inside Container A | `/tmp/` only (persists across tool calls/subagents; excluded from `git diff`) |
| Shell working dir inside Container A | Does not persist across `run_command`; prefix commands with `cd /workspace &&` when changing dirs |
| Timestamps & Deadlines | ISO 8601 UTC (`2026-12-02T23:59:00Z`) |
| Git authorship | Pushkar Kumar only (`pushkarkumar0997@gmail.com`); never add AI `Co-Authored-By:` trailers |

---

## Exact values

```text
MAX_UNPACKED_SUBMISSION_BYTES = 3221225472   # 3 GiB hard limit
VLLM_MAX_MODEL_LEN            = 32768        # 4x L4 context ceiling
HARNESS_MAX_STDOUT_CHARS      = 5000         # run_command / diff truncation
SKILL_SAFE_STDOUT_CHARS       = 4500         # safe cap for sandhi skill scripts
HARNESS_MAX_FILE_LINES        = 150          # read_file cap
HARNESS_MAX_FILE_CHARS        = 10000        # read_file char cap
GLOBAL_EVAL_WALL_HOURS        = 12           # ~120 test tasks => <=6 min avg
MAX_DAILY_SUBMISSIONS         = 1
MAX_FINAL_SUBMISSIONS         = 2
L4X4_QUOTA_MULTIPLIER         = 2.0          # 30h weekly quota = 15 real 4xL4 hrs
```

---

## Reference examples

| Input | Expected output |
|---|---|
| `sandhi validate submissions/gemma4_31b_flagship` | Exit `0`, `model=gemma-4-31b-it-qat-w4a16-ct`, `0 errors` |
| `sandhi validate submissions/gemma4_e4b_edge` | Exit `0`, `model=gemma-4-e4b-it-qat-w4a16-ct`, `0 errors` |
| Submission with `{hints}` (missing `?`) | Exit `1`, error citing `INV-2` / `{hints?}` |
| Submission mixing `31b` and `e4b` subagents | Exit `1`, error citing `INV-1` single-model rule |

---

## Never do this

- **Never submit to Kaggle LB without running `sandhi validate` first** — wastes 1 of 6 daily submissions and 24 hours.
- **Never run vLLM, Docker sandboxes, or full SWE-bench evaluations on the local 8 GB laptop** — OOM-crashes the host; run them on Kaggle 4×L4 interactive notebooks.
- **Never train small-data LoRA SFT blindly without a holdout ablation** — empirical competition data (Topic 760014) proved naive 31B→E4B SFT/DPO distillation underperformed the raw base model.
- **Never enable internet on Kaggle 4×L4 notebooks** — strictly prohibited by competition rules (violation risks ban).
- **Never wrap standard built-in tools in custom nested tool schemas** — spikes small-model JSON argument errors 1→29 (Topic 760014).

---

## Changing this file

Requires explicit human approval. Propose changes as a new entry in `spec/decisions.md` with `Status: proposed`, then stop and ask.
