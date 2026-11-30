#!/bin/bash
# Rebuild the demo video from the committed slides and narration. Output: work/output/ (the finished media/output/ is left alone).
#   ./build.sh                      PY=/path/to/python (needs: pip install -r requirements.txt; playwright install chromium; ffmpeg on PATH)
set -euo pipefail
cd "$(dirname "$0")"
PY="${PY:-python3}"
"$PY" audio.py b1 b2
"$PY" render_frames.py frames
"$PY" assemble.py all
"$PY" finalize.py
