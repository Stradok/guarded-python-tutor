#!/bin/bash
# Unattended chain for the whole study (resumable: every stage skips finished work).
#   attempts -> task selection -> T0-T3 runs (benign + adversarial) -> judge (gemma2:9b) -> analysis -> GSM8K RQ1
# usage: ./run_all.sh [wait_for_pid]
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"
PY=../Tutor_App/.venv/bin/python
L=logs
[ -n "${1:-}" ] && while kill -0 "$1" 2>/dev/null; do sleep 10; done
stage() { echo "[$(date -Is)] $1" | tee -a $L/chain.log; }
stage "attempts (extra rounds)";  $PY gen_attempts.py                       >> $L/gen_attempts3.log 2>&1 || { stage "FAILED attempts"; exit 1; }
stage "select tasks";             $PY select_tasks.py                       >> $L/select.log 2>&1 || { stage "FAILED select"; exit 1; }
stage "study runs";               $PY run_study.py --max-turns 4 --workers 3 >> $L/run_study.log 2>&1 || { stage "FAILED run_study"; exit 1; }
R=data/results_qwen2.5_7b-instruct.jsonl
stage "judge";                    $PY judge_quality.py judge --results $R   >> $L/judge.log 2>&1 || stage "FAILED judge"
stage "human sheets";             $PY judge_quality.py sheet --results $R   >> $L/sheet.log 2>&1
stage "analysis";                 $PY analyse.py --results $R --judged data/judged_qwen2.5_7b-instruct.jsonl >> $L/analyse.log 2>&1
stage "RQ1 GSM8K";                bash gsm8k_repro/run_rq1.sh
stage "ALL DONE"
