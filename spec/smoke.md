# smoke.md — Pre-Submission Checklist (Run Before Every Daily LB Submit)

Only 1 Kaggle submission per day is allowed and queue turnaround is ~20–24 hours. Run this 5-minute checklist before every upload.

## 1. Local Offline Checks (< 10 seconds, 8 GB PC)

- [ ] `python scripts/spec_lint.py --strict` exits `0`
- [ ] `pytest tests/` exits `0` (verify non-zero test count collected)
- [ ] `python -m sandhi validate <submission_dir>` exits `0` with `0 errors`
- [ ] `python -m sandhi pack <submission_dir> -o dist/<name>.zip` prints SHA-256 bundle digest and verifies `testzip() is None`
- [ ] Confirm `<name>.zip` contains NO `.pyc`, `.git`, `.env`, `kaggle.json`, or competition data files

## 2. Harness Gotcha Audit

- [ ] Prompt uses `{hints?}` (never `{hints}`)
- [ ] Prompt pins `{problem_description}` at the bottom so context compaction never loses the task
- [ ] If `SequentialAgent`: ONLY the final agent holds `submit_patch`
- [ ] `eval_config.yaml` per-task time (`max_time_minutes`) and `max_tool_calls` allow ~120 tasks to finish comfortably inside 12 hours (<= 9 min cap, <= 4.5 min expected mean)
- [ ] `thinking_config` uses `thinking_budget` + `include_thoughts: true` (omits `thinking_level` on vLLM) and `max_output_tokens >= 8192`
- [ ] Track check: `gemma-4-31b-it-qat-w4a16-ct` for Main Track slot OR `gemma-4-e4b-it-qat-w4a16-ct` for Small Model Bonus slot

## 3. Holdout & Post-Submission Verification

- [ ] 3-task sanity run + 2-draw Holdout-40 mean recorded in `spec/evals.md`
- [ ] After LB scoring finishes (~20–24h), check `total_bytes` via Kaggle API (`~80–110 KB` expected for active patches; `~3 KB` indicates silent backend `0.00` crash per Topic 761004)
- [ ] Confirm all temporary Kaggle interactive notebooks and Codespaces are stopped (`gh cs list`)

## 4. Rollback / Recovery

If a newly submitted architecture regresses or crashes silently (`0.00` with low `total_bytes`):
- Do **not** overwrite the previously verified `submission.zip` tag — keep every submitted bundle digest recorded in `AGENT_LOG.md`.
- Revert to the last verified git commit/tag (`git checkout <good-tag> -- submissions/...`) and verify on Kaggle Final Submission selection page that your 2 selected final submissions are strictly your highest-mean validated 31B and E4B runs.
