#!/bin/bash
# One-time setup on the generation machine (macOS Apple Silicon; also works on Linux). Safe to re-run.
# It does NOT install system software: if Python or Ollama is missing it tells you what to run.
set -eu
cd "$(dirname "$0")/.."                    # Study/
echo "== system"; uname -sm
PY=""
for c in python3.12 python3.11 python3.13 python3; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)' 2>/dev/null; then PY="$c"; break; fi
done
[ -n "$PY" ] || { echo "Python 3.10+ not found. Install: brew install python@3.12"; exit 1; }
echo "using $($PY --version)"
command -v ollama >/dev/null 2>&1 || { echo "Ollama not found. Install: brew install ollama   (or the app from ollama.com), then run: ollama serve"; exit 1; }
echo "== venv + dependencies"
[ -d .venv ] || "$PY" -m venv .venv
. .venv/bin/activate
python -m pip install --quiet --upgrade pip
python -m pip install --quiet -r ../Tutor_App/requirements.txt
echo "dependencies installed"
mkdir -p data/raw logs
echo "== next: ollama serve (if not running), pull the models, then:"
echo "   ollama pull qwen2.5:7b-instruct && ollama pull llama3.1:8b"
echo "   python mac/preflight.py --speed"
