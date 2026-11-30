#!/bin/bash
# waits for the Qwen chain (exact PID passed as $1), then runs the Llama chain if the model is present
cd "$(dirname "$0")/.."
while kill -0 "$1" 2>/dev/null; do sleep 30; done
if ollama list | grep -q "^llama3.1:8b"; then ./run_chain.sh llama3.1:8b 0 1 2; else echo "[$(date -u +%FT%TZ)] llama3.1:8b not present; Llama chain not started" >> logs/chain_llama3.1_8b.log; fi
