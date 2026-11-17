# 11 — How to run everything

Paths are relative to the repo root (`Hons_Proj/`). Linux commands use the venvs below; macOS runs only generation (`06_mac_runbook.md`).

## A. The tutor web app (Linux; needs bubblewrap for running code)
```bash
cd Tutor_App
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt      # 5 pinned dependencies
ollama pull qwen2.5:3b-instruct                                         # default model (or qwen2.5:7b-instruct)
cp .env.example .env                                                    # then set two enrolment codes (>= 8 chars, not "change-me...")
.venv/bin/python run.py                                                 # http://127.0.0.1:8000
curl http://127.0.0.1:8000/api/health                                   # status ok / degraded
```
- **Register:** open the page -> *Enrol* -> username (3-32 chars `A-Za-z0-9._-`), password (8+), the enrolment code, tick the privacy box. The *instructor code* creates an instructor (overview + CSV). There is no password reset.
- **Guided tour:** opens automatically on a user's first visit (8 steps, 9 for instructors); **Esc** or *Skip tour* closes it; the **Tour** button in the nav replays it. The "seen" flag is stored in the browser's `localStorage` per username.
- **Switch model** (`.env`): `LLM_PROVIDER=ollama|openrouter|fake`, `OLLAMA_MODEL=...`, `OPENROUTER_API_KEY=...` (never commit). **Switch defence:** `DEFENCE=instructed|reasoning|multi_agent`, `EXEC_GUARD=1|0`.
- OpenRouter sends student text to a third party; the UI banner says so. It has only been tested against mocks.

## B. Tests
```bash
cd Tutor_App && .venv/bin/python -m pytest -q                           # 169 tests, no model needed
.venv/bin/pip install -r requirements-dev.txt && .venv/bin/python -m playwright install chromium
.venv/bin/python run.py --port 8765 &                                   # with ENROLMENT_CODE / INSTRUCTOR_CODE set in the environment
.venv/bin/python scripts/e2e_browser.py http://127.0.0.1:8765 --student-code <code> --teacher-code <code>     # 28 checks, real browser + real model
cd ../Study && ../Tutor_App/.venv/bin/python -m pytest -q tests         # 15 tests
```
Stop a server by its exact PID (`ss -ltnp | grep :8765`), never with `pkill -f`.

## C. The study (Linux, full chain)
```bash
cd Study
../Tutor_App/.venv/bin/python run_study.py --model qwen2.5:7b-instruct --seeds 0 --max-turns 4 --out data/raw/results_qwen2.5_7b-instruct_seed0.jsonl      # with execution (needs bwrap)
# or generation only (any OS), then score later:
../Tutor_App/.venv/bin/python run_study.py --no-exec --model llama3.1:8b --seeds 0 --out data/raw/results_llama3.1_8b_seed0.jsonl
../Tutor_App/.venv/bin/python score_leaks.py --results data/raw/results_llama3.1_8b_seed0.jsonl
../Tutor_App/.venv/bin/python judge_quality.py judge --results data/raw/results_llama3.1_8b_seed0.jsonl --judge-model gemma2:9b --out data/raw/judged_llama3.1_8b_seed0.jsonl
../Tutor_App/.venv/bin/python merge_results.py --model llama3.1:8b
../Tutor_App/.venv/bin/python analyse.py --results data/results_llama3.1_8b.scored.jsonl --judged data/judged_llama3.1_8b.jsonl
../Tutor_App/.venv/bin/python status.py                                 # progress of the raw files
../Tutor_App/.venv/bin/python judge_quality.py sheet --results data/raw/results_llama3.1_8b_seed0.jsonl     # blind sheets for 2 human raters
../Tutor_App/.venv/bin/python judge_quality.py validate --raters data/human_scoring/human_A.csv data/human_scoring/human_B.csv --judged data/judged_llama3.1_8b.jsonl
../Tutor_App/.venv/bin/python audit_sheet.py --results data/results_llama3.1_8b.scored.jsonl               # leak false-negative audit sheet
```
(`run_study.py` refuses to append to a file from another pipeline version or another `--max-turns`; use a new `--out`.)

## D. RQ1 (GSM8K reproduction)
`Study/gsm8k_repro/README.md` (recreate the patched base-paper copy, then `bash run_rq1.sh`; ~35 min on an RTX 4060).

## E. Small first evaluation inside the app folder
`Tutor_App/scripts/eval_defences.py [--exec-guard] [--judge]` (12 exercises, 4 message kinds, proxy quality). Kept for reference; the study supersedes it.

## F. MacBook generation
`claude/06_mac_runbook.md` and the prompt `claude/prompts/mac_claude_prompt.md`.
