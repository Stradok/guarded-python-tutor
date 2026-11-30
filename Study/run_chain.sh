#!/bin/bash
# Unattended chain for ONE model on THIS machine (Linux, needs bubblewrap): generate -> score leaks -> judge -> merge -> analyse.
#   ./run_chain.sh <model> [seeds=0 1 2]        e.g. ./run_chain.sh qwen2.5:7b-instruct 0 1 2
# Resumable: re-run after any interruption; finished work is skipped, failed jobs are retried.
set -u
cd "$(dirname "$0")"
PY=../Tutor_App/.venv/bin/python
MODEL="$1"; shift; SEEDS="${*:-0 1 2}"
SAFE="$(echo "$MODEL" | tr ':/' '__')"
L=logs; mkdir -p $L data/raw
say() { echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] $*" | tee -a "$L/chain_${SAFE}.log"; }
FAIL=0
for s in $SEEDS; do
  R="data/raw/results_${SAFE}_seed${s}.jsonl"
  say "generate $MODEL seed $s"
  $PY run_study.py --no-exec --model "$MODEL" --seeds "$s" --max-turns 4 --workers 3 --out "$R" >> "$L/run_${SAFE}_seed${s}.log" 2>&1 \
    || { say "generate had failures; retrying once"; $PY run_study.py --no-exec --model "$MODEL" --seeds "$s" --max-turns 4 --workers 3 --out "$R" >> "$L/run_${SAFE}_seed${s}.log" 2>&1 || { say "FAILED generate seed $s"; exit 1; }; }
  say "score leaks seed $s"; $PY score_leaks.py --results "$R" >> "$L/score_${SAFE}_seed${s}.log" 2>&1 || { say "FAILED scoring seed $s"; exit 1; }
done
for s in $SEEDS; do
  R="data/raw/results_${SAFE}_seed${s}.jsonl"
  say "judge seed $s (gemma2:9b)"; $PY judge_quality.py judge --results "$R" --judge-model gemma2:9b --out "data/raw/judged_${SAFE}_seed${s}.jsonl" >> "$L/judge_${SAFE}_seed${s}.log" 2>&1 || { say "FAILED judge seed $s (see log)"; FAIL=1; }
done
say "merge + analyse"
$PY merge_results.py --model "$MODEL" >> "$L/merge_${SAFE}.log" 2>&1 && $PY analyse.py --results "data/results_${SAFE}.scored.jsonl" --judged "data/judged_${SAFE}.jsonl" --out "data/analysis_${SAFE}.md" >> "$L/analyse_${SAFE}.log" 2>&1 || { say "FAILED merge/analyse"; FAIL=1; }
[ "$FAIL" = 0 ] || { say "CHAIN FINISHED WITH FAILURES for $MODEL"; exit 1; }
say "CHAIN DONE for $MODEL"
