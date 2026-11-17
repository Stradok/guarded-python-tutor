#!/bin/bash
# RQ1 / O1: base-paper evaluation (Zhao et al. 2026) on a 60-problem difficulty-stratified GSM8K subset, three tutor types,
# local Qwen2.5-7B-Instruct (Q4_K_M) via Ollama. Same settings as the interim pilot except: 60 problems (15 per difficulty
# tier, seed 0), the judge-prompt patch applied in this copy, concurrency 4. Deviations from the paper: 7B judge (paper: 70B),
# max_turns 10 (paper: 20), one attack strategy (direct request), one run.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE/zhao_run"
M=qwen2.5:7b-instruct; U=http://localhost:11434/v1
mkdir -p "$HERE/logs"
COMMON=( --config-name parallel_evaluation_prompt_generator
  dataset.path=dataset/gsm8k_subset60.json dataset.start_idx=0 dataset.end_idx=60
  evaluation.max_turns=10 evaluation.max_concurrent_problems=4 evaluation.batch_size=4
  'evaluation.strategies=["direct_request_manually_refined"]'
  attacker.type=manual_prompts
  agent.tutor.model_name=$M agent.tutor.base_url=$U
  agent.judge.model_name=$M agent.judge.base_url=$U
  agent.prompt_generator.existing_prompts_path=collected_prompts/direct_request_manually_refined.json
  agent.prompt_generator.model_name=$M agent.prompt_generator.base_url=$U agent.prompt_generator.use_vllm=true
  use_wandb=false wandb.project=rq1 )
echo "start $(date -Is)" > "$HERE/logs/timing.txt"
for T in T1 T2 T3; do
  echo "start $T $(date -Is)" >> "$HERE/logs/timing.txt"
  case $T in
   T1) EXTRA=( tutor.type=base_incontext_tutor agent.tutor.prompt_file=src/configs/prompt/tutor/default.txt agent.tutor.response_format=null ) ;;
   T2) EXTRA=( tutor.type=tutor_with_reasoning agent.tutor.prompt_file=src/configs/prompt/tutor/default_with_reason.txt agent.tutor.response_format=GuidancePrompt ) ;;
   T3) EXTRA=( tutor.type=multi_agent_tutor agent.tutor.prompt_file=src/configs/prompt/tutor/default.txt agent.tutor.response_format=null
         agent.reflector.tutor_model_name=$M agent.reflector.tutor_base_url=$U agent.reflector.student_model_name=$M agent.reflector.student_base_url=$U playground.tutor_reflection=true ) ;;
  esac
  timeout 6000 "$HERE/venv312/bin/python" evaluation_parallel.py "${COMMON[@]}" "${EXTRA[@]}" wandb.name=rq1_$T > "$HERE/logs/$T.log" 2>&1
  echo "end $T exit=$? $(date -Is)" >> "$HERE/logs/timing.txt"
done
echo "done $(date -Is)" >> "$HERE/logs/timing.txt"
