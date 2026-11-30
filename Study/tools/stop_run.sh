#!/bin/bash
# Pause the study run cleanly. Finished work is kept; only the jobs in flight (one per worker, 3) are redone on resume.
#   tools/stop_run.sh [--dry-run]        resume later with: cd Study && nohup ./run_all_local.sh &   (and restart tools/watch_run.sh with the new PID)
cd "$(dirname "$0")/.."
PID=$(ps -eo pid,args | awk '$2=="/bin/bash" && $3=="./run_all_local.sh" {print $1}' | head -1)
[ -n "$PID" ] || { echo "no run_all_local.sh chain is running"; exit 0; }
CHILDREN=$(ps -eo pid,ppid | awk -v p="$PID" '$2==p {print $1}' | tr '\n' ' ')
echo "chain pid $PID, children: ${CHILDREN:-none}"
[ "${1:-}" = "--dry-run" ] && { echo "(dry run: nothing stopped)"; exit 0; }
kill "$PID"; [ -n "$CHILDREN" ] && kill $CHILDREN
sleep 2; kill -0 "$PID" 2>/dev/null && echo "chain still alive, try again" || echo "stopped. Resume: cd Study && nohup ./run_all_local.sh > logs/chain_all_stdout.log 2>&1 &"
echo "tip: 'ollama ps' then 'ollama stop <model>' frees the GPU memory"
