#!/bin/bash
# Run ONE unit of work: a model and a seed over all 60 tasks x 4 configurations (no code is executed on this machine).
#   mac/run_phase.sh <model> <seed> [max_turns=4] [workers=2] [limit]
# e.g. mac/run_phase.sh llama3.1:8b 0          mac/run_phase.sh qwen2.5:7b-instruct 0 4 2 3   (limit 3 = smoke test)
# Resumable: run it again after any interruption (power cut, sleep) and it continues where it stopped.
set -eu
cd "$(dirname "$0")/.."                    # Study/
[ $# -ge 2 ] || { sed -n '2,6p' "$0"; exit 2; }
MODEL="$1"; SEED="$2"; TURNS="${3:-4}"; WORKERS="${4:-2}"; LIMIT="${5:-}"
if [ -f .venv/bin/activate ]; then . .venv/bin/activate; PYBIN=python; else PYBIN=python3; echo "WARNING: no Study/.venv (run mac/setup_mac.sh); using system python3"; fi
SAFE="$(echo "$MODEL" | tr ':/' '__')"
if [ -n "$LIMIT" ]; then OUT="data/raw/smoke_${SAFE}_seed${SEED}.jsonl"; else OUT="data/raw/results_${SAFE}_seed${SEED}.jsonl"; fi
mkdir -p logs data/raw
LOG="logs/run_${SAFE}_seed${SEED}.log"
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) start model=$MODEL seed=$SEED turns=$TURNS workers=$WORKERS out=$OUT" | tee -a "$LOG"
CMD=("$PYBIN" run_study.py --no-exec --model "$MODEL" --seeds "$SEED" --max-turns "$TURNS" --workers "$WORKERS" --out "$OUT")
[ -n "$LIMIT" ] && CMD+=(--limit "$LIMIT")
RC=0
if command -v caffeinate >/dev/null 2>&1; then caffeinate -i "${CMD[@]}" >> "$LOG" 2>&1 || RC=$?; else "${CMD[@]}" >> "$LOG" 2>&1 || RC=$?; fi
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) end rc=$RC" | tee -a "$LOG"
[ "$RC" -eq 0 ] || echo "rc=$RC: see $LOG (rc=1 with 'error record(s)' means some jobs failed: just run this command again to retry them)"
exit $RC
