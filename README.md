# Sandhi (सन्धि)

**Deterministic AST-Grounded Patch Engine & Local-First Open-Weight SWE Agent Runtime.**

In Panini's *Ashtadhyayi* (the world's oldest formal generative grammar), **Sandhi (सन्धि)** is the exact, rule-governed structural junction where separate elements fuse cleanly while preserving every invariant. **Sandhi** applies that same principle to autonomous software engineering with open-weight models (Gemma 4 2B–31B): pairing deterministic AST/call-graph navigation, safe verification deltas, and declarative ADK agent orchestration so single-GPU open models produce surgical, verified patches offline.

---

## Dual Mission

1. **Competition Sprint (Deadline: Dec 2, 2026 23:59 UTC):**
   Compete in [Google - The Gemma 4 Developer Agent Competition](https://www.kaggle.com/competitions/gemma-4-developer-agent) across **both** final submission slots:
   - **Slot 1 — Main Prize (\$65,000):** `gemma-4-31b-it-qat-w4a16-ct` (`submissions/gemma4_31b_flagship/`)
   - **Slot 2 — Small Model Bonus (\$10,000):** `gemma-4-e4b-it-qat-w4a16-ct` (`submissions/gemma4_e4b_edge/`)
2. **Reusable, Commercializable Product (Post-Competition):**
   An Apache 2.0 open-core **air-gapped / local-first SWE agent runtime** for enterprises, research labs, and developers running open-weight models on consumer or single-node GPUs:
   - Portable declarative agent profiles (`agent.yaml` + `skills/`) compatible with Google ADK, vLLM, and Ollama
   - Zero-dependency AST symbol/caller/test locators (`locate.py`) and pre-submission test-delta/hygiene verifiers (`verify_delta.py`)
   - Offline submission validator & reproducible variance-aware evaluation harness (`sandhi validate`, `sandhi pack`)

---

## Quick Start

```bash
# Validate both submission bundles against all Kaggle harness rules (<1s, low RAM)
python -m sandhi validate submissions/gemma4_31b_flagship
python -m sandhi validate submissions/gemma4_e4b_edge

# Package a verified submission.zip with deterministic SHA-256 digest
python -m sandhi pack submissions/gemma4_31b_flagship -o dist/sandhi_31b_v1.zip
python -m sandhi pack submissions/gemma4_e4b_edge -o dist/sandhi_e4b_v1.zip

# Run spec lint + fast unit tests locally
python scripts/spec_lint.py --strict
pytest tests/ -v
```

---

## Repository Layout

- `BRIEF.md` — 1-page sprint dashboard, next action, active remote quotas, copy-paste agent prompt
- `CONTRACT.md` — unbreakable competition + product invariants (`INV-1`..`INV-6`)
- `AGENTS.md` — agent rules, autonomy checkpoints, 8 GB local PC guardrails & cloud compute routing
- `docs/COMPETITION_INTEL.md` — distilled rules, leaderboard reality, 4×L4 constraints, and empirical forum findings
- `docs/HARNESS_REFERENCE.md` — official Kaggle `swegemma` harness technical specification
- `src/sandhi/` — offline submission validator, packager, and CLI
- `submissions/` — declarative ADK agent profiles & deterministic stdlib skill scripts (`locate.py`, `verify_delta.py`)
- `spec/` — product, architecture, 6-day sprint plan, tasks, evals, smoke checklist, decisions

Licensed under **Apache 2.0**.
