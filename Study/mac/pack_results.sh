#!/bin/bash
# Bundle the raw results (and run logs) to send back to the project owner. Contains no secrets, only model outputs.
set -eu
cd "$(dirname "$0")/.."                    # Study/
STAMP="$(date -u +%Y%m%d_%H%M%S)"
OUT="results_to_send_${STAMP}.tar.gz"
FILES=(); for f in data/raw/*.jsonl; do [ -e "$f" ] && FILES+=("$f"); done
[ ${#FILES[@]} -gt 0 ] || { echo "no result files in data/raw/"; exit 1; }
LOGS=(); for f in logs/*.log; do [ -e "$f" ] && LOGS+=("$f"); done
tar czf "$OUT" "${FILES[@]}" ${LOGS[@]+"${LOGS[@]}"}              # ${arr[@]+...}: empty-array safe on bash 3.2 with set -u
echo "created Study/$OUT (${#FILES[@]} result file(s), ${#LOGS[@]} log(s))"
( command -v shasum >/dev/null && shasum -a 256 "$OUT" ) || ( command -v sha256sum >/dev/null && sha256sum "$OUT" ) || true
