#!/bin/bash
# Watch the study chain: writes logs/STATUS.txt every minute and sends a desktop notification when the chain finishes,
# stops unexpectedly, or when free disk drops below the limit.   usage: tools/watch_run.sh <chain_pid> [min_free_mb=800]
set -u
cd "$(dirname "$0")/.."
PID="$1"; LIMIT="${2:-800}"
note() { echo "[$(date -u +%FT%TZ)] NOTIFY: $1" >> logs/watch.log; command -v notify-send >/dev/null && notify-send "Study run" "$1" 2>/dev/null || true; }
low=0
while true; do
  free_mb=$(( $(df --output=avail -k / | tail -1) / 1024 ))
  {
    echo "updated: $(date -u +%FT%TZ)   free disk: ${free_mb} MB"
    echo "chain running: $(kill -0 "$PID" 2>/dev/null && echo yes || echo no)"
    echo "last chain event: $(tail -1 logs/chain_all.log 2>/dev/null)"
    ../Tutor_App/.venv/bin/python status.py 2>/dev/null
  } > logs/STATUS.txt.tmp && mv logs/STATUS.txt.tmp logs/STATUS.txt
  if [ "$free_mb" -lt "$LIMIT" ] && [ "$low" -eq 0 ]; then low=1; note "Disk low: ${free_mb} MB free. The study run may fail; free some space."; fi
  [ "$free_mb" -ge "$LIMIT" ] && low=0
  if ! kill -0 "$PID" 2>/dev/null; then
    if tail -3 logs/chain_all.log | grep -q "ALL DONE"; then note "Study run FINISHED (ALL DONE). Next: python Study/make_summary.py"; else note "Study run STOPPED before finishing. See Study/logs/chain_all.log, then re-run Study/run_all_local.sh"; fi
    break
  fi
  sleep 60
done
