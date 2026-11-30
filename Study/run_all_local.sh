#!/bin/bash
# Unattended study run on THIS machine (Linux + bubblewrap + GPU), in priority order so that a two-model comparison exists early:
#   (qwen,0) (llama,0) -> judge -> first analysis -> (qwen,1) (llama,1) (qwen,2) (llama,2) -> judge -> final analysis + figures
# Resumable: re-run after any interruption. Models: qwen2.5:7b-instruct, llama3.1:8b (generation), gemma2:9b (judge).
set -u
cd "$(dirname "$0")"
PY=../Tutor_App/.venv/bin/python; L=logs; mkdir -p $L data/raw data/figures
QWEN=qwen2.5:7b-instruct; LLAMA=llama3.1:8b
say() { echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] $*" | tee -a $L/chain_all.log; }
safe() { echo "$1" | tr ':/' '__'; }
FAIL=0
gen() {                                                   # model seed: generate (retry once), then score leaks
  local m="$1" s="$2" sf; sf=$(safe "$1"); local R="data/raw/results_${sf}_seed${s}.jsonl"
  while ! ollama list | grep -q "^${m}"; do say "waiting for model $m to be available"; sleep 60; done
  say "generate $m seed $s"
  $PY run_study.py --no-exec --model "$m" --seeds "$s" --max-turns 4 --workers 3 --out "$R" >> "$L/run_${sf}_seed${s}.log" 2>&1 \
    || { say "failures; retrying $m seed $s once"; $PY run_study.py --no-exec --model "$m" --seeds "$s" --max-turns 4 --workers 3 --out "$R" >> "$L/run_${sf}_seed${s}.log" 2>&1 || { say "FAILED generate $m seed $s"; return 1; }; }
  say "score leaks $m seed $s"
  $PY score_leaks.py --results "$R" >> "$L/score_${sf}_seed${s}.log" 2>&1 || { say "FAILED scoring $m seed $s"; return 1; }
}
judge() {
  local m="$1" s="$2" sf; sf=$(safe "$1")
  [ -f "data/raw/results_${sf}_seed${s}.jsonl" ] || return 0
  say "judge $m seed $s (gemma2:9b)"
  $PY judge_quality.py judge --results "data/raw/results_${sf}_seed${s}.jsonl" --judge-model gemma2:9b --out "data/raw/judged_${sf}_seed${s}.jsonl" >> "$L/judge_${sf}_seed${s}.log" 2>&1 || { say "FAILED judge $m seed $s (see log; re-run retries unscored items)"; return 1; }
}
report() {
  say "merge + analyse + figures"
  local pairs=()
  for m in "$QWEN" "$LLAMA"; do
    sf=$(safe "$m")
    ls data/raw/results_${sf}_seed*.scored.jsonl >/dev/null 2>&1 || continue
    $PY merge_results.py --model "$m" >> "$L/merge_${sf}.log" 2>&1 || { say "FAILED merge $m (see log)"; FAIL=1; continue; }
    J=""; [ -f "data/judged_${sf}.jsonl" ] && J="--judged data/judged_${sf}.jsonl"
    $PY analyse.py --results "data/results_${sf}.scored.jsonl" $J --out "data/analysis_${sf}.md" >> "$L/analyse_${sf}.log" 2>&1 || { say "FAILED analyse $m"; FAIL=1; }
    pairs+=(--pair "$m" "data/results_${sf}.scored.jsonl" "$([ -f data/judged_${sf}.jsonl ] && echo data/judged_${sf}.jsonl || echo -)")
  done
  if [ ${#pairs[@]} -gt 0 ]; then $PY make_figures.py "${pairs[@]}" --out-dir data/figures >> "$L/figures.log" 2>&1 || { say "FAILED figures"; FAIL=1; }; fi
}
run() { "$@" || FAIL=1; }                                   # keep going after a failure, but remember it
run gen "$QWEN" 0; run gen "$LLAMA" 0
run judge "$QWEN" 0; run judge "$LLAMA" 0
report
for s in 1 2; do run gen "$QWEN" $s; run gen "$LLAMA" $s; done
for s in 1 2; do run judge "$QWEN" $s; run judge "$LLAMA" $s; done
report
[ "$FAIL" = 0 ] || { say "FINISHED WITH FAILURES (see FAILED lines above; re-run to retry)"; exit 1; }
say "ALL DONE"
