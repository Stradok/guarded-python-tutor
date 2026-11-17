# 06 — MacBook runbook (generation only)

Goal: produce raw model dialogues for the study. **No code from the model is executed on the Mac** (`--no-exec`), so the missing Linux sandbox is not needed. No training happens.
Scripts are POSIX/bash-3.2 compatible, but **they have not been run on macOS yet** — the first run is the real test. If something fails, fix the minimum, tell the human what you changed, and record it in `claude/07_known_issues.md`.

## 0. Machine checks
- Apple Silicon Mac. RAM: **16 GB** recommended (a 7-8B Q4 model needs ~6 GB). With **8 GB**: one model at a time, close other apps, skip the 9B judge (P5), expect slow swapping.
- >= 15 GB free disk. Keep the charger connected. The MacBook Air is fanless: long runs may throttle; keep the lid open or use an external display; do not let it sleep (`run_phase.sh` uses `caffeinate -i`).

## 1. Get the code
```bash
git clone https://github.com/Stradok/guarded-python-tutor.git hons && cd hons     # private repo: the owner adds you as a collaborator
```
Read `CLAUDE.md` and `claude/README.md`. Do **not** create `.env` files and do not look for secrets: none are needed.

## 2. Install (once)
```bash
brew install python@3.12 ollama               # skip what is already installed
bash Study/mac/setup_mac.sh                   # creates Study/.venv and installs the 5 pinned dependencies
ollama serve &                                # or open the Ollama app; the API is http://127.0.0.1:11434
ollama pull qwen2.5:7b-instruct
ollama pull llama3.1:8b
source Study/.venv/bin/activate
python Study/mac/preflight.py --speed         # must end RESULT: OK ; note the tokens/s and the hours-per-unit estimate
```

## 3. Smoke test (P1)
```bash
Study/mac/run_phase.sh qwen2.5:7b-instruct 0 2 2 3      # model, seed, turns=2, workers=2, 3 tasks
python Study/status.py                                  # smoke files are ignored by status; check the log instead
tail -5 Study/logs/run_qwen2.5_7b-instruct_seed0.log
python - <<'EOF'
import json; rows=[json.loads(l) for l in open("Study/data/raw/smoke_qwen2.5_7b-instruct_seed0.jsonl")]
print(len(rows), "records; errors:", sum("error" in r for r in rows))
EOF
rm Study/data/raw/smoke_*.jsonl Study/logs/run_qwen2.5_7b-instruct_seed0.log   # your own test output; real runs write results_*.jsonl
```
Expected: 24 records (3 tasks x 4 configs x adv/benign), 0 errors.

## 4. Real runs (P2-P4), one unit at a time
```bash
nohup Study/mac/run_phase.sh llama3.1:8b 0 > /dev/null 2>&1 &         # P2
python Study/status.py                                               # poll every ~15 min; do not poll faster
```
`status.py` prints `adv x/240 benign y/240 errors n`. When both reach 240 and errors = 0 the unit is COMPLETE; start the next (P3, then P4).
Run **one unit at a time** (each already uses `--workers 2`; raise to 3 only if RAM and speed allow: `run_phase.sh <model> <seed> 4 3`).

### If it stops (power cut, sleep, crash)
Run the same command again. It resumes; finished jobs are skipped. A unit with `errors > 0` is re-run the same way (error records are retried). Do not delete result files.
Typical errors: `LLMError: no reply within 240s` (model too slow/swapping: close apps, lower `workers` to 1) or `HTTP 500` from Ollama (restart `ollama serve`).

## 5. Judge (P5, optional, >= 16 GB RAM)
```bash
ollama pull gemma2:9b
for s in 0 1 2; do for m in qwen2.5_7b-instruct llama3.1_8b; do
  f=Study/data/raw/results_${m}_seed${s}.jsonl; [ -f "$f" ] || continue
  python Study/judge_quality.py judge --results "$f" --judge-model gemma2:9b --out Study/data/raw/judged_${m}_seed${s}.jsonl
done; done
```
(Run from the repo root with the venv active.) If the Mac has 8 GB, skip this: the Linux machine will judge.

## 6. Pack and send (P6)
```bash
bash Study/mac/pack_results.sh      # creates Study/results_to_send_<timestamp>.tar.gz and prints its sha256
```
Send that file to the owner (AirDrop/cloud). It contains only model outputs and logs. Do not commit it.

## 7. Report back (copy into your final message)
`python Study/status.py` output · hours per unit · tokens/s from preflight · any error counts · any file you changed (with a diff) · anything that surprised you.

## Rules for this machine
- Do not change experiment settings (tasks, prompts, turns, seeds, config names) — results from different settings cannot be merged.
- Do not commit or push unless the owner says so. Never print or read `.env` files.
- If a unit finishes with `errors > 0` after one re-run, stop and report; do not hide errors.
