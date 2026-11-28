# Sandhi (सन्धि)

**Deterministic AST-Grounded Patch Engine & Local-First Open-Weight SWE Agent Runtime.**

In Panini's *Ashtadhyayi* (the world's oldest formal generative grammar), **Sandhi (सन्धि)** is the exact, rule-governed structural junction where separate elements fuse cleanly while preserving every invariant. **Sandhi** applies that same principle to autonomous software engineering with open-weight models (Gemma 4 2B–31B): pairing deterministic AST/call-graph navigation, fresh-context 2-stage verification, non-destructive `/tmp` candidate synthesis, and declarative ADK agent orchestration so single-node open models produce surgical, verified patches offline.

---

## Dual Mission & Live Sprint Status (Team **Vimarsha**)

1. **Competition Sprint (Deadline: Dec 2, 2026 23:59 UTC):**
   Compete in [Google - The Gemma 4 Developer Agent Competition](https://www.kaggle.com/competitions/gemma-4-developer-agent) across **both** final submission slots:
   - **Slot 1 — Main Prize (\$65,000):** `gemma-4-31b-it-qat-w4a16-ct` — **`v3` 2-stage fresh-context architecture (`submissions/gemma4_31b_flagship_v3/`)** scored **`20.5 ± 0.5 / 40 (51.25%)`** on 2-draw Holdout-40 (`20/40` & `21/40`, Pass@2 **`23/40 = 57.5%`**, **`14/14 = 100%` on `requests`**, `5.06%` edit error rate, `~7.5h@120t / ~9.4h@150t` — beating `v0`'s `47.5%` while staying safely under Kaggle's 12h wall!); anti-paralysis **`v4`** (`submissions/gemma4_31b_flagship_v4/`) is running our final 2-draw shootout tonight.
   - **Slot 2 — Small Model Bonus (\$10,000):** `gemma-4-e4b-it-qat-w4a16-ct` — **`v2` 2-stage `SequentialAgent` (`submissions/gemma4_e4b_edge_v2/`)** jumped **`+36.4%`** over `v1` & `v4` (`13.75% → 18.75%`, Pass@2 `25.0%`, `0/80` timeouts, `proj_150h = 4.91h`) and is **LIVE ON KAGGLE LB (`ref=59050127`)**!
   - **Full Scoreboard, Architectures & 11 Mistake Postmortems:** See **[`EXPERIMENTS.md`](EXPERIMENTS.md)**.
2. **Reusable, Commercializable Product (Post-Competition):**
   An Apache 2.0 open-core **air-gapped / local-first SWE agent runtime** for enterprises, research labs, and developers running open-weight models on consumer or single-node GPUs:
   - Portable declarative agent profiles (`agent.yaml` + `sub_agents/` + `skills/`) compatible with Google ADK, vLLM, and Ollama
   - Zero-dependency AST symbol/caller/test locators (`locate.py`) and pre-submission test-delta/hygiene verifiers (`verify_delta.py`)
   - Offline submission validator, deterministic packager & zero-internet Kaggle 4×L4 Holdout-40 evaluation harness (`sandhi validate`, `sandhi pack`, `sandhi build-eval-nb`, `sandhi push-eval-nb`)

---

## Quick Start

```bash
# Validate any submission bundle against all Kaggle harness & ADK rules (<1s, low RAM)
python -m sandhi validate submissions/gemma4_31b_flagship_v3
python -m sandhi validate submissions/gemma4_e4b_edge_v4
python -m sandhi validate submissions/gemma4_e4b_edge_v5

# Package a verified submission.zip with deterministic SHA-256 digest
python -m sandhi pack submissions/gemma4_31b_flagship_v3 -o dist/sandhi_31b_v3.zip
python -m sandhi pack submissions/gemma4_e4b_edge_v4 -o dist/sandhi_e4b_v4.zip

# Run spec lint + fast serial unit tests locally (8 GB RAM safe)
python scripts/spec_lint.py --strict
pytest tests/ -v
```

---

## Repository Layout

- `EXPERIMENTS.md` — master 4×L4 benchmark scoreboard, architecture evolution, LB postmortems, and all 11 mistakes & fixes
- `BRIEF.md` — 1-page sprint dashboard, next action, active remote quotas, copy-paste agent prompt
- `CONTRACT.md` — unbreakable competition + product invariants (`INV-1`..`INV-6`)
- `AGENTS.md` — agent rules, autonomy checkpoints, 8 GB local PC guardrails & cloud compute routing
- `AGENT_LOG.md` — append-only session journal & remote compute/quota ledger
- `docs/COMPETITION_INTEL.md` & `docs/HARNESS_REFERENCE.md` — distilled rules, leaderboard reality, forum findings & official `swegemma` spec
- `src/sandhi/` — offline submission validator, packager, Holdout-40 notebook builder, Kaggle REST pusher & CLI
- `submissions/` — 8 versioned declarative ADK submission profiles (`31B v0/v2/v3` + `E4B v1/v2/v3/v4/v5`) & stdlib skills
- `spec/` — product, architecture, 6-day sprint plan, tasks, evals, smoke checklist, decisions (`D-001`..`D-007`)
- `scripts/` & `tests/` — strict spec linter (`spec_lint.py`), CI gate, and eval-tagged unit tests (`INV-*`, `G-*`, `N-*`)

Licensed under **Apache 2.0**.
