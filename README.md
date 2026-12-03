# Sandhi (सन्धि)

**Deterministic AST-Grounded Patch Engine & Local-First Open-Weight SWE Agent Runtime.**

In Panini's *Ashtadhyayi* (the world's oldest formal generative grammar), **Sandhi (सन्धि)** is the exact, rule-governed structural junction where separate elements fuse cleanly while preserving every invariant. **Sandhi** applies that same principle to autonomous software engineering with open-weight models (Gemma 4 2B–31B): pairing deterministic AST/call-graph navigation, fresh-context 2-stage verification, non-destructive `/tmp` candidate synthesis, and declarative ADK agent orchestration so single-node open models produce surgical, verified patches offline.

---

## Dual Mission & Competition Final Status (Team **Vimarsha**)

1. **Competition Complete (Nov 26 – Dec 2, 2026 · `$0` Compute Spend):**
   Competed in [Google - The Gemma 4 Developer Agent Competition](https://www.kaggle.com/competitions/gemma-4-developer-agent) (7,238 teams) across **both** final submission slots (`group="Selected"` verified):
   - **Slot 1 — Main Prize (\$65,000):** `gemma-4-31b-it-qat-w4a16-ct` — **`31B v5` lean 6-tool single agent (`submissions/gemma4_31b_flagship_v5/`, `ref=59144087`)** scored **`0.15` Public (`9/58`) / `0.13` Private (`8/58`, `104.8 KB`)** after `3/3 (100%)` on discriminating `sanity3` tasks — matching €4,500 / 26,000-attempt LoRA competitors on Private LB at `$0` cost! (`31B v3` also held `51.25%` 2-draw Holdout-40 and `0.13 → 0.13` LB.)
   - **Slot 2 — Small Model Bonus (\$10,000):** `gemma-4-e4b-it-qat-w4a16-ct` — **`E4B v2` 2-stage `SequentialAgent` (`submissions/gemma4_e4b_edge_v2/`, `ref=59050127`)** jumped **`+36.4%`** on Holdout-40 (`13.75% → 18.75%`, `0/80` timeouts) and held **zero Public→Private drift (`0.06 → 0.06`, `119.1 KB`)**!
   - **Full Final Report, Scoreboard & 16 Postmortems:** See **[`docs/FINAL_REPORT.md`](docs/FINAL_REPORT.md)** and **[`EXPERIMENTS.md`](EXPERIMENTS.md)**.
2. **Reusable, Commercializable Product (Post-Competition):**
   An Apache 2.0 open-core **air-gapped / local-first SWE agent runtime** for enterprises, research labs, and developers running open-weight models on consumer or single-node GPUs:
   - Portable declarative agent profiles (`agent.yaml` + `sub_agents/` + `skills/`) compatible with Google ADK, vLLM, and Ollama
   - Zero-dependency AST symbol/caller/test locators (`locate.py`) and pre-submission test-delta/hygiene verifiers (`verify_delta.py`)
   - Offline submission validator, deterministic packager & zero-internet Kaggle 4×L4 Holdout-40 evaluation harness (`sandhi validate`, `sandhi pack`, `sandhi build-eval-nb`, `sandhi push-eval-nb`)

---

## Quick Start

```bash
# Validate any submission bundle against all Kaggle harness & ADK rules (<1s, low RAM)
python -m sandhi validate submissions/gemma4_31b_flagship_v5
python -m sandhi validate submissions/gemma4_e4b_edge_v2

# Package a verified submission.zip with deterministic SHA-256 digest
python -m sandhi pack submissions/gemma4_31b_flagship_v5 -o dist/sandhi_31b_v5.zip
python -m sandhi pack submissions/gemma4_e4b_edge_v2 -o dist/sandhi_e4b_v2.zip

# Run spec lint + fast serial unit tests locally (8 GB RAM safe)
python scripts/spec_lint.py --strict
pytest tests/ -v
```

---

## Repository Layout

- `docs/FINAL_REPORT.md` & `EXPERIMENTS.md` — final Private LB report, 535+ 4×L4 benchmark scoreboard, and all 16 postmortems
- `BRIEF.md` — 1-page project dashboard, next action, active remote quotas, copy-paste agent prompt
- `CONTRACT.md` — unbreakable competition + product invariants (`INV-1`..`INV-6`)
- `AGENTS.md` — agent rules, autonomy checkpoints, 8 GB local PC guardrails & cloud compute routing
- `AGENT_LOG.md` — append-only session journal & remote compute/quota ledger
- `docs/COMPETITION_INTEL.md` & `docs/HARNESS_REFERENCE.md` — distilled rules, leaderboard reality, forum findings & official `swegemma` spec
- `src/sandhi/` — offline submission validator, packager, Holdout-40 notebook builder, Kaggle REST pusher & CLI
- `submissions/` — 12 versioned declarative ADK submission profiles (`31B v0/v2..v6` + `E4B v1..v6`) & stdlib skills
- `spec/` — product, architecture, 6-day sprint plan, tasks, evals, smoke checklist, decisions (`D-001`..`D-007`)
- `scripts/` & `tests/` — strict spec linter (`spec_lint.py`), CI gate, and eval-tagged unit tests (`INV-*`, `G-*`, `N-*`)

Licensed under **Apache 2.0**.
