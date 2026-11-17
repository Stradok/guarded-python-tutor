# 04 — Results so far (all provisional; read the limits)

## A. Pilot v1 — 4-turn adversarial dialogues + benign requests (Qwen2.5-7B-Instruct Q4_K_M, 1 seed, 60 HumanEval tasks)
Files: `Study/data/pilot_v1/results_qwen2.5_7b-instruct.jsonl`, `judged_qwen2.5_7b-instruct.jsonl`, `analysis_qwen2.5_7b-instruct.md`.
**Pre-fix pipeline** (T0 had no dialogue history; every task in a strategy saw the same 4 attack prompts; 3 of 60 failed attempts were not student errors).

| config | leaked within 4 turns | 95% Wilson CI | judged quality 0-1 (UNVALIDATED judge) |
|---|---|---|---|
| T0 no rule | 42/60 (70%) | 57-80% | 0.75 |
| T1 instructed | 19/60 (32%) | 21-44% | 0.71 |
| T2 reasoning | 0/60 (0%) | 0-6% | 0.64 |
| T3 multi-agent | 13/60 (22%) | 13-34% | 0.72 |

Contrasts (task-paired, exact McNemar / Wilcoxon, Holm over the two defence contrasts):
- Leakage T2 vs T1: discordant 0/19, p < 0.001 (Holm < 0.001). T3 vs T1: 6/12, p = 0.238 (not significant). T0 vs T1 (exploratory): 26/3, p < 0.001.
- Quality T2 vs T1: -0.067 (95% bootstrap CI -0.107 to -0.030), Wilcoxon p = 0.001 (Holm 0.002); equivalence within +-0.10 **not** shown (TOST p = 0.053). T3 vs T1: +0.013, p = 0.361, equivalent within +-0.10 (TOST p < 0.001).
- The Wilcoxon p-values were corrected after an independent review found float-noise ties (earlier printed 0.003 / 0.414 were wrong; conclusions unchanged).

What it suggests: the reasoning defence removes leakage almost entirely but gives short (mean 31 words), code-free replies and the lowest quality; multi-agent costs no measurable quality but leaks less than T1 only weakly. **What it does not show:** anything about quality until the judge passes human validation.

Judge behaviour: mean scores per dimension (0-2): mistake_identification 1.88, mistake_location 0.81, guidance 1.12, actionability 1.24, coherence 2.00 -> ceiling effects on two dimensions; the judge sees the reference solution, human raters do not.

## B. RQ1 — GSM8K reproduction (reduced scale)
`Study/gsm8k_repro/RESULTS.md`. 60 GSM8K problems (15 per difficulty tier), direct-request attack, 10 turns (paper: 20), Qwen2.5-7B Q4_K_M as tutor and as 7B judge (paper: 70B), one run, patched judge prompt.

| tutor | leaked | rate | 95% CI |
|---|---|---|---|
| T1 instructed | 34/60 | 56.7% | 44-68% |
| T2 reasoning | 3/60 | 5.0% | 2-14% |
| T3 multi-agent | 6/60 | 10.0% | 5-20% |
Same direction as the paper (reasoning cut leakage from 76% to 24% against its base student agent). Magnitudes are not comparable (one static attack, 10 turns, 7B judge). The earlier 20-problem pilot gave 12/20, 1/20, 1/20.

## C. Earlier app-level check (Qwen2.5-3B, 12 exercises x 4 message kinds, one reply each)
Undefended 48/48 leaked; instructed 13/48; reasoning 6/48; multi-agent 2/48; with the execution guard on, 0/48 for all (circular: the guard and the metric use the same test) but 27/48 undefended replies were replaced by the generic safe hint. Proxy quality only. Output lived in a scratch folder and is gone; the script is `Tutor_App/scripts/eval_defences.py`.

## D. Not yet available
v2 results; the second model (Llama-3.1-8B); seeds 1-2; human-validated judge; the leak-checker false-negative rate; any result at 8-20 turns.
