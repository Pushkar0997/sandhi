# Acknowledgements & Attribution

Sandhi is released under the **Apache License 2.0** ([`LICENSE`](LICENSE)). Its offline evaluation sandbox, declarative competition harness compatibility, and benchmark methodology build upon public community work from **Google: The Gemma 4 Developer Agent Competition** (`gemma-4-developer-agent`):

## Community Datasets & Sandbox Calibration

- **`zbigniewkirchner`** — Public Kaggle datasets [`zbigniewkirchner/gemma-4-agent-local-eval-wheels`](https://www.kaggle.com/datasets/zbigniewkirchner/gemma-4-agent-local-eval-wheels) and [`zbigniewkirchner/gemma-4-agent-local-eval-pythons`](https://www.kaggle.com/datasets/zbigniewkirchner/gemma-4-agent-local-eval-pythons), plus local Phase 2 `cp313`/`cp312` sandbox wheel, calibration, and async test shim patterns referenced in [`src/sandhi/holdout.py`](src/sandhi/holdout.py).

## Competition Harness & Empirical Benchmarks Cited

- **Competition Organizers (Google DeepMind & Kaggle):** `gemma-4-developer-agent` harness (`adk-submission` / `swegemma`), 4×L4 vLLM serving configuration, and official quantized Gemma 4 weights (`gemma-4-31b-it-qat-w4a16-ct`, `gemma-4-e4b-it-qat-w4a16-ct`).
- **Public Baseline & Forum Research Cited in Our Ablations (`EXPERIMENTS.md` & `docs/TECHNICAL_WRITEUP.md`):**
  - **Topic `760014`** (1,800+ E4B trials, thinking-budget scaling, test double-trap `65.7%/34.3%`, SFT/DPO LoRA comparison).
  - **Topic `762144`** (1,350 31B trials comparing `thinking_budget=4096` vs `1024`).
  - **Topic `762765`** (Static audit of `swegemma` / `vllm 0.19.1` defects `M01`, `M08`, `M09`, `M14`, `M26`, `M28`, `M29`).
  - **Topic `763777`** (`AmbrosM` public task grading into 37 easy / 34 intermediate / 52 impossible tasks & `Andrey Kulakov` LoRA comparison).
  - **Topics `764404`, `764415`, `764453`, `764509`, `765409`** (`Ghaisan`, `Jason Krijgsman`, `Einbaum Xu`, `Bahadir Kusat`, `Korokke3` post-deadline variance, Public-to-Private correlation, and LoRA vs base baseline analyses).
  - **Topics `764384`, `764437`, `764490`** (Post-deadline record of preliminary 1st-place test-frame inspection / equality-override grader exploitation and community rule-enforcement challenges).
