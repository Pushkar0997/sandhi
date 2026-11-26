# product.md — Sandhi (सन्धि)

## 1. One-sentence definition

Sandhi lets developers and teams turn single-GPU open-weight models (Gemma 4 2B–31B) into reliable, offline autonomous software-repair agents by pairing deterministic AST/call-graph navigation and test-delta verification with declarative multi-agent orchestration.

## 2. Problem statement

Frontier cloud coding agents are inaccessible for air-gapped, privacy-sensitive, or budget-constrained teams, while small open-weight models (4B–31B quantized) collapse on real multi-turn SWE repositories: they burn tool budgets wandering large repos, fail ~40% of file edits on string mismatches, get fooled by pre-existing green/red test suites, and stall on context truncation.

## 3. Target user

- **Immediate (Nov 26 – Dec 2, 2026):** Solo competitive ML/systems engineer targeting **1st–3rd Place (\$65k Main Track)** and **1st Place (\$10k Small Model Bonus)** in Google DeepMind's Gemma 4 Developer Agent Competition.
- **Post-competition product users:** Privacy-conscious software teams, indie engineers, and research labs running local/on-prem open-weight models (via vLLM or Ollama) who need automated bug triage, deterministic patch synthesis, and reproducible SWE agent evaluation without sending source code to third-party APIs.

## 4. Core promise

Given a Python repository and an issue description, Sandhi locates the exact AST symbols and candidate tests deterministically in one call, drives an open-weight Gemma 4 agent within strict step/token budgets, validates patch syntax and test deltas cleanly, and outputs a minimal, verifiable unified diff completely offline.

## 5. Non-goals (mandatory)

1. **No cloud LLM API dependency at runtime.** Sandhi's core runtime must work 100% air-gapped against local/self-hosted open-weight models.
2. **No blind large-scale LoRA pre-training/RL infrastructure during the 6-day sprint.** Only invest in targeted LoRA/rejection-sampling fine-tuning if offline 40-task holdout proves a reproducible >= +3 task gain over our base+harness system.
3. **No multi-language (JS/Rust/C++) AST support before Dec 2.** Python 3.13 stdlib AST first; generalize language adapters after the competition.
4. **No web dashboard or SaaS billing during the competition sprint.** CLI + portable ADK YAML + Apache 2.0 Python package first; commercial packaging comes post-deadline.

## 6. Success metrics and anti-metric

1. **Primary metric (Competition Main Track — \$65k):** Private & Public LB resolution rate **> 0.26–0.30** with `gemma-4-31b-it-qat-w4a16-ct` (current Public LB #1 is `0.24`).
2. **Secondary metric (Small Model Bonus — \$10k):** Private & Public LB resolution rate **> 0.14–0.18** with `gemma-4-e4b-it-qat-w4a16-ct` (current Small Model LB #1 is `0.12`).
3. **Offline reliability metric:** 2-draw mean resolution rate on Holdout-40 with <= 5% empty-patch rate and 0 schema/timeout crashes.
4. **Product readiness metric (post-Dec 2):** Clean `pip install -e .` CLI (`sandhi validate`, `sandhi pack`, `sandhi locate`, `sandhi verify`) reusable on any local Python repo + vLLM/Ollama endpoint.
5. **Anti-metric (DO NOT OPTIMIZE):** Chasing single-draw Public LB fluctuations (noise is ±3 tasks) or inflating harness complexity that increases tool-JSON error rates.

## 7. Glossary

- **Sandhi (सन्धि):** Sanskrit grammatical term for an exact, rule-governed structural suture/transformation.
- **Container A / Container B:** Kaggle's two isolated Docker sandboxes (agent execution vs hermetic `pytest` verification).
- **Holdout-40:** Fixed 40-task stratified validation subset from the 129 public tasks evaluated across >= 2 draws.
- **Test Double-Trap:** The empirical phenomenon where ~65.7% of unmodified repos pass existing tests (false positives) while ~34.3% are spec changes where old tests assert buggy behavior (false negatives).
