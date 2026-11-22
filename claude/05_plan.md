# 05 — Plan and phases

A **unit of work** = one model x one seed over all 60 tasks x 4 configurations = 240 adversarial dialogues (4 turns each) + 240 benign replies.
Raw output file: `Study/data/raw/results_<model>_seed<s>.jsonl` with `adv` = 240 and `benign` = 240 records and 0 errors when complete.
Generation size is roughly 330,000 generated tokens per unit (the Mac's `preflight.py --speed` converts your measured tokens/s into hours;
for reference the Linux RTX 4060 did one unit in about 1.1 h with 3 parallel requests).

| Phase | What | Where | Command / acceptance |
|---|---|---|---|
| **P0** | Setup + preflight | Mac | `bash Study/mac/setup_mac.sh`; models pulled; `python Study/mac/preflight.py --speed` ends `RESULT: OK` |
| **P1** | Smoke test | Mac | `Study/mac/run_phase.sh qwen2.5:7b-instruct 0 2 2 3` finishes rc=0, 0 error records in `data/raw/smoke_*.jsonl`. Delete the smoke file afterwards |
| **P2** | Llama-3.1-8B, seed 0 | Mac | `Study/mac/run_phase.sh llama3.1:8b 0` -> `python Study/status.py` shows COMPLETE |
| **P3** | Qwen2.5-7B, seed 0 (v2 pipeline) | Mac | `Study/mac/run_phase.sh qwen2.5:7b-instruct 0` |
| **P4** | Seeds 1 and 2 for both models (4 units) | Mac | `run_phase.sh <model> 1` and `... 2` |
| **P5** | Judge benign replies (optional on the Mac; needs >= 16 GB RAM) | Mac or Linux | `ollama pull gemma2:9b` then per unit `python Study/judge_quality.py judge --results Study/data/raw/results_<m>_seed<s>.jsonl --judge-model gemma2:9b --out Study/data/raw/judged_<m>_seed<s>.jsonl` |
| **P6** | Pack and send | Mac | `bash Study/mac/pack_results.sh` -> send `Study/results_to_send_*.tar.gz` to the owner |
| **P7** | Score leaks, merge, analyse | Linux | `python score_leaks.py --results data/raw/results_<m>_seed<s>.jsonl` (each), `python merge_results.py --model <m>`, `python analyse.py --results data/results_<m>.scored.jsonl --judged data/judged_<m>.jsonl` |
| **H1** | Validate the judge | Human x2 raters | open `Study/tools/score_sheet.html` in a browser, load `human_A.csv` (rater A) or `human_B.csv` (rater B) from `Study/data/pilot_v1/human_scoring/`, score the 50 items (0/1/2 on five questions, blind), **Export**, then `python judge_quality.py validate --raters ... --judged ...` -> accept if Spearman >= 0.7 |
| **H2** | Label 120 replies for false negatives | Human | load `Study/data/pilot_v1/leak_audit.csv` in the same `score_sheet.html` (it switches to yes/no mode), Export; then count `yes` per configuration using `leak_audit_KEY.csv` |
| **D** | Decide the defence; set `DEFENCE=` default; deploy; ethics | Human + Linux | after P7 + H1 |
| **R** | Write the report; record the video | Human | due 9 Apr / 15 Apr 2027 |

Priority if time is short: P2 (second model, seed 0), then P3, then seeds. Each unit is independent and resumable, so stop at any point.

**Not planned** (compute): 20-turn dialogues (the report's number). Estimated 5x the generation cost of a 4-turn unit per model/seed; decide after seeing P2/P3 timing and
whether any config still leaks late. If wanted, run `run_phase.sh <model> <seed> 8` into a *separate* file (a different `max_turns` is refused in the same file on purpose).

## Acceptance criteria for the study to count
1. Every unit file COMPLETE (240 + 240, 0 errors) for each model/seed that is reported. 2. `analyse.py` run on scored + merged files.
3. Judge validated (Spearman >= 0.7) or quality results labelled provisional. 4. Deviations from the report listed (see `Study/README.md`).
