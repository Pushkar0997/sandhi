# Sandhi (सन्धि)

**Deterministic AST-Grounded Patch Engine & Local-First Open-Weight SWE Agent Runtime — Apache 2.0.**

**[Live Interactive Explainer](https://pushkar0997.github.io/sandhi/) · [Technical Writeup](docs/TECHNICAL_WRITEUP.md) · [Final Competition Report](docs/FINAL_REPORT.md) · [Experiment Ledger (550 Runs)](EXPERIMENTS.md)**

In Panini's *Ashtadhyayi* (the world's oldest formal generative grammar), **Sandhi (सन्धि)** is the rule-governed junction where separate elements fuse while preserving every invariant. **Sandhi** applies that principle to autonomous open-weight software engineering (Gemma 4 `E4B`–`31B`): pairing offline ADK schema/AST validation, zero-internet 4×L4 Holdout-40 evaluation, fresh-context 2-stage verification, and non-destructive `/tmp` patch recovery under **`$0` compute spend**.

---

## Final Competition Outcomes — Team **Vimarsha** (`7,238` Teams)

Evaluated in [Google - The Gemma 4 Developer Agent Competition](https://www.kaggle.com/competitions/gemma-4-developer-agent) (`58` tasks per split, `2026-11-26` to `2026-12-02`) from an **8 GB RAM / 2-core Windows laptop** + Kaggle's free **29.94h / 30.0h** 4×L4 quota (`$0.00` spent):

| Track & Final Slot | Profile & Ref | Holdout-40 / Sanity-3 | Public LB | Private LB | `total_bytes` | Takeaway |
|---|---|---|---:|---:|---:|---|
| **Slot 1 — Main 31B (\$65k Track)** | [`31B v5`](submissions/gemma4_31b_flagship_v5/) (`ref=59144087`) | `3/3 (100%)` `sanity3` | **`0.15`** (`9/58`) | **`0.13`** (`8/58`) | `104,762 B` | Matches `€4,500` / 26k-attempt LoRA Private LB (`Topic 764415`) at **\$0** |
| **Slot 2 — E4B Edge (\$10k Bonus)** | [`E4B v2`](submissions/gemma4_e4b_edge_v2/) (`ref=59050127`) | `18.75%` H40 (`0/80` TO) | **`0.06`** (`4/58`) | **`0.06`** (`4/58`) | `119,090 B` | **0.00 Public→Private drift**; cleanly beat single-agent `E4B v6` (`0.03` Priv) |
| Offline Benchmark Champion | [`31B v3`](submissions/gemma4_31b_flagship_v3/) (`ref=59112123`) | **`51.25%`** H40 (`14/14` `requests`) | `0.13` (`8/58`) | **`0.13`** (`8/58`) | `72,071 B` | Proved fresh-context Stage 2 (`82.1%` solve when reached) & `1024` think floor |

**Product Roadmap (M3, Apache 2.0):** [`sandhi run`](spec/plan.md) for local Ollama/vLLM/OpenAI-compatible execution on arbitrary Python repos. See [`ACKNOWLEDGEMENTS.md`](ACKNOWLEDGEMENTS.md) for dataset & empirical research credits (including `zbigniewkirchner`).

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

- `docs/TECHNICAL_WRITEUP.md` & `docs/FINAL_REPORT.md` — full technical writeup, Private LB analysis, and competition closure
- `site/` — [interactive GitHub Pages explainer](https://pushkar0997.github.io/sandhi/) (architecture tabs, experiment lab, noise & selection simulator)
- `EXPERIMENTS.md` — master 550-episode 4×L4 benchmark scoreboard, LB postmortems, and all 16 mistakes & fixes
- `ACKNOWLEDGEMENTS.md` — upstream dataset (`zbigniewkirchner`), harness, and forum attribution
- `BRIEF.md`, `CONTRACT.md`, `AGENTS.md`, `AGENT_LOG.md` — project dashboard, invariants (`INV-1`..`INV-6`), guardrails & compute ledger
- `src/sandhi/` — offline submission validator, packager, Holdout-40 notebook builder, Kaggle REST pusher & CLI
- `submissions/` — 12 versioned declarative ADK submission profiles (`31B v0/v2..v6` + `E4B v1..v6`) & stdlib skills
- `spec/` — product, architecture, sprint plan, tasks, evals, smoke checklist, decisions (`D-001`..`D-007`)
- `scripts/` & `tests/` — strict spec linter (`spec_lint.py`), CI gate, and eval-tagged unit tests (`INV-*`, `G-*`, `N-*`)

Licensed under **Apache 2.0** ([`LICENSE`](LICENSE)).
