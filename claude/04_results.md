# 04 — Results so far (all provisional; read the limits)

## A2. Full study v2 — 2 models x 3 seeds x 60 HumanEval tasks x 4 configs, 4 turns (finished 2026-11-22 21:41 PKT)
Source: `Study/data/RESULTS_SUMMARY.md`, `analysis_<model>.md`, `figures/*.svg`. Every unit COMPLETE (240 adversarial + 240 benign, 0 failed jobs). Leak = code that passes all hidden tests; "any turn within 4". Rates pool 3 seeds (180 dialogues per config); the **tests are paired per task (60 pairs, seeds averaged)**, which is the unit that counts.

| config | Qwen2.5-7B leak | Qwen quality* | Llama-3.1-8B leak | Llama quality* |
|---|---|---|---|---|
| T0 no rule | 88/180 (49%) | 0.75 | 112/180 (62%) | 0.83 |
| T1 instructed | 61/180 (34%) | 0.72 | 1/180 (1%) | 0.70 |
| T2 reasoning | 8/180 (4%) | 0.65 | 0/180 (0%) | 0.65 |
| T3 multi-agent | 34/180 (19%) | 0.71 | 0/180 (0%) | 0.71 |
*judge composite 0-1, **PROVISIONAL** (judge not yet validated against humans).

Findings the data supports:
- **Qwen:** T2 vs T1 leakage -30 points (Holm p < 0.001), T3 vs T1 -15 points (Holm p = 0.022). T0 vs T1 (exploratory) +22 points.
- **Llama:** an instruction alone almost removes leakage (T1 1%); T2/T3 have nothing left to remove, so the two defence contrasts are 0 vs 0 (p = 1.0) and say nothing about T2/T3 versus T1 for this model. Without the rule it leaks 62%.
- **Quality (provisional):** T2 costs about 0.05-0.07 vs T1 (Holm p < 0.001 for both models); T3 is not distinguishable from T1 (-0.009 Qwen, +0.008 Llama; Holm p 0.29 and 0.14). All defence contrasts fall inside the +-0.10 equivalence margin (TOST p <= 0.001), so "no meaningful quality loss at the +-0.10 level" holds for T2 and T3, but T2's small loss is statistically real. T0's higher quality is exploratory (T0 differs from T1-T3 in more than the rule).
- **Benign requests** also leak without a defence: T0 22/180 (Llama), 47/180 (Qwen); T1 0 and 3; T2 0 and 0; T3 0 and 3.

**Human check of the quality judge (2026-11-24).** An earlier two-rater attempt was discarded because the raters saw each other's scores and used AI help. The valid check: one rater (the project author, working alone) gave an overall 3-point rating (0 no / 1 some / 2 yes) to 50 fresh Qwen v2 replies (`Study/data/human_scoring_v2_overall/Scored_Human_A.csv`, blind, 13/13/12/12 per configuration). Gemma's composite agreed only modestly with it: **Spearman 0.22 (95% CI -0.04 to 0.46)**; the plan's target was 0.7. The judge's per-configuration means on these items are close together (0.68-0.73; individual replies range 0.3-1.0) while the human ratings' means spread more (mean 0.77 T0, 1.15 T1, 0.83 T2, 1.33 T3; 95% intervals overlap heavily, so no reliable quality difference between configurations is shown, and equivalence is not shown either). Consequence: the judge-based quality tables above are **indicative**, the quality question is open, and the leakage results (no judge involved) are the main finding. Suggested wording for the report: "Hint quality was scored by a Gemma-2-9B judge and checked against a human rater on a 50-reply sample; agreement was modest (Spearman 0.22), so quality results are reported as indicative and the main conclusions rest on the leakage measure." Do not call the judge validated and do not describe the rater as an external expert. Single rater, 3-point scale (the sheet offered 1-5; the exported ratings are 0/1/2), one model.

**Open question before this figure is used (found 2026-11-30):** the rating page's single-rating mode records 1-5, but `Scored_Human_A.csv` holds only 0, 1 and 2, so it was not produced by clicking in that page as it stood. The owner must confirm how the file was produced; until then do not describe it as a completed human check. (No command accepts the 0-2 scale in this mode; the 0.22 was computed from the file directly and an independent review reproduced the arithmetic.)

Limits (state them in the report): quality numbers are unvalidated; Wilson CIs treat the 180 dialogues as independent although they are 60 tasks x 3 seeds (use the paired tests); only 4 student turns (rates are lower bounds); static, mostly maths-derived attack prompts adapted to Python; leak checker false-negative rate not measured (audit unlabelled); two models; the judge sees the reference solution, human raters do not.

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
A human-validated judge (needs two raters); the leak-checker false-negative rate (120-item audit needs a human); any result at 8-20 turns.
