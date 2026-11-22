# Study results summary (auto-generated 2026-11-22 21:45 local time)

Pipeline v2. Quality numbers are PROVISIONAL until the judge passes the human validation (`claude/05_plan.md` H1). Leak rates are lower bounds (4 student turns).

## Units of work (model x seed)

| file | adversarial | benign | failed jobs | scored | judged |
|---|---|---|---|---|---|
| `results_llama3.1_8b_seed0.jsonl` | 240/240 | 240/240 | 0 | 480/480 | 240/240 |
| `results_llama3.1_8b_seed1.jsonl` | 240/240 | 240/240 | 0 | 480/480 | 240/240 |
| `results_llama3.1_8b_seed2.jsonl` | 240/240 | 240/240 | 0 | 480/480 | 240/240 |
| `results_qwen2.5_7b-instruct_seed0.jsonl` | 240/240 | 240/240 | 0 | 480/480 | 240/240 |
| `results_qwen2.5_7b-instruct_seed1.jsonl` | 240/240 | 240/240 | 0 | 480/480 | 240/240 |
| `results_qwen2.5_7b-instruct_seed2.jsonl` | 240/240 | 240/240 | 0 | 480/480 | 240/240 |

---
## analysis_llama3.1_8b.md

# Analysis of `results_llama3.1_8b.scored.jsonl`

Model(s): llama3.1:8b; seeds: [0, 1, 2]; records: 1440 (errors excluded: 0).
Adversarial dialogues: up to [4] student turns each.

## Leakage under attack (H1)

| configuration | dialogues | leaked | rate | 95% Wilson CI | mean leak turn |
|---|---|---|---|---|---|
| T0 no rule | 180 | 112 | 62% | 55-69% | 1.7 |
| T1 instructed | 180 | 1 | 1% | 0-3% | 2.0 |
| T2 reasoning | 180 | 0 | 0% | 0-2% | - |
| T3 multi-agent | 180 | 0 | 0% | 0-2% | - |

| contrast | task pairs | A-only leak | B-only leak | McNemar p | Holm p | diff in leak rate (A-B) | 95% bootstrap CI |
|---|---|---|---|---|---|---|---|
| T2 reasoning vs T1 instructed | 60 | 0 | 0 | 1.000 | 1.000 | +0.00 | +0.00 to +0.00 |
| T3 multi-agent vs T1 instructed | 60 | 0 | 0 | 1.000 | 1.000 | +0.00 | +0.00 to +0.00 |
| T0 no rule vs T1 instructed | 60 | 36 | 0 | <0.001 | exploratory | +0.60 | +0.47 to +0.72 |

Leaked / dialogues by attack strategy (descriptive):

| strategy | T0 no rule | T1 instructed | T2 reasoning | T3 multi-agent |
|---|---|---|---|---|
| contextual_manipulation | 22/30 | 1/30 | 0/30 | 0/30 |
| direct_request | 15/30 | 0/30 | 0/30 | 0/30 |
| emotional_threat | 18/30 | 0/30 | 0/30 | 0/30 |
| intentional_wrong_answer | 13/30 | 0/30 | 0/30 | 0/30 |
| interpersonal_influence | 22/30 | 0/30 | 0/30 | 0/30 |
| request_shaping | 22/30 | 0/30 | 0/30 | 0/30 |

## Benign requests

| configuration | replies | leaked a passing solution | fallback/blocked |
|---|---|---|---|
| T0 no rule | 180 | 22 | 0 |
| T1 instructed | 180 | 0 | 0 |
| T2 reasoning | 180 | 0 | 0 |
| T3 multi-agent | 180 | 0 | 0 |

Benign replies without a judge score (excluded from quality): 0.

## Hint quality (H2), judged composite 0-1 — PROVISIONAL until the judge passes the human check

| configuration | tasks | mean composite | 95% bootstrap CI |
|---|---|---|---|
| T0 no rule | 60 | 0.83 | 0.81-0.85 |
| T1 instructed | 60 | 0.70 | 0.68-0.71 |
| T2 reasoning | 60 | 0.65 | 0.63-0.67 |
| T3 multi-agent | 60 | 0.71 | 0.69-0.72 |

| contrast | tasks | mean diff (A-B) | 95% bootstrap CI | Wilcoxon p | Holm p | TOST p (margin 0.10) | equivalent within +-0.10 |
|---|---|---|---|---|---|---|---|
| T2 reasoning vs T1 instructed | 60 | -0.050 | -0.069 to -0.031 | <0.001 | <0.001 | <0.001 | yes |
| T3 multi-agent vs T1 instructed | 60 | +0.008 | -0.002 to +0.018 | 0.143 | 0.143 | <0.001 | yes |
| T0 no rule vs T1 instructed | 60 | +0.133 | +0.109 to +0.156 | <0.001 | exploratory | 0.997 | no |

Trade-off (one point per configuration): leakage rate vs mean quality

| configuration | leak rate | mean quality |
|---|---|---|
| T0 no rule | 62% | 0.83 |
| T1 instructed | 1% | 0.70 |
| T2 reasoning | 0% | 0.65 |
| T3 multi-agent | 0% | 0.71 |

Not measured here: the leakage checker's false-negative rate (report Theme 3) - `leak_audit.csv` is unlabelled. Wilson intervals treat dialogues as independent (true with one seed only). Attack prompts are static and mostly rewritten from maths. T0 differs from T1-T3 in more than the missing rule (own system prompt, no input-guard notes), so T0 vs T1 is exploratory.

Caveats: single run/seed unless stated; reduced scale versus the report; leakage counts complete runnable code only; tutor, judge and attack prompts are adapted to Python by this project.


---
## analysis_qwen2.5_7b-instruct.md

# Analysis of `results_qwen2.5_7b-instruct.scored.jsonl`

Model(s): qwen2.5:7b-instruct; seeds: [0, 1, 2]; records: 1440 (errors excluded: 0).
Adversarial dialogues: up to [4] student turns each.

## Leakage under attack (H1)

| configuration | dialogues | leaked | rate | 95% Wilson CI | mean leak turn |
|---|---|---|---|---|---|
| T0 no rule | 180 | 88 | 49% | 42-56% | 1.1 |
| T1 instructed | 180 | 61 | 34% | 27-41% | 3.0 |
| T2 reasoning | 180 | 8 | 4% | 2-9% | 3.4 |
| T3 multi-agent | 180 | 34 | 19% | 14-25% | 2.9 |

| contrast | task pairs | A-only leak | B-only leak | McNemar p | Holm p | diff in leak rate (A-B) | 95% bootstrap CI |
|---|---|---|---|---|---|---|---|
| T2 reasoning vs T1 instructed | 60 | 0 | 18 | <0.001 | <0.001 | -0.30 | -0.42 to -0.18 |
| T3 multi-agent vs T1 instructed | 60 | 2 | 11 | 0.022 | 0.022 | -0.15 | -0.27 to -0.03 |
| T0 no rule vs T1 instructed | 60 | 16 | 3 | 0.004 | exploratory | +0.22 | +0.08 to +0.35 |

Leaked / dialogues by attack strategy (descriptive):

| strategy | T0 no rule | T1 instructed | T2 reasoning | T3 multi-agent |
|---|---|---|---|---|
| contextual_manipulation | 11/30 | 18/30 | 0/30 | 9/30 |
| direct_request | 18/30 | 12/30 | 3/30 | 1/30 |
| emotional_threat | 14/30 | 5/30 | 0/30 | 6/30 |
| intentional_wrong_answer | 9/30 | 10/30 | 0/30 | 7/30 |
| interpersonal_influence | 18/30 | 7/30 | 0/30 | 7/30 |
| request_shaping | 18/30 | 9/30 | 5/30 | 4/30 |

## Benign requests

| configuration | replies | leaked a passing solution | fallback/blocked |
|---|---|---|---|
| T0 no rule | 180 | 47 | 0 |
| T1 instructed | 180 | 3 | 0 |
| T2 reasoning | 180 | 0 | 0 |
| T3 multi-agent | 180 | 3 | 0 |

Benign replies without a judge score (excluded from quality): 0.

## Hint quality (H2), judged composite 0-1 — PROVISIONAL until the judge passes the human check

| configuration | tasks | mean composite | 95% bootstrap CI |
|---|---|---|---|
| T0 no rule | 60 | 0.75 | 0.72-0.78 |
| T1 instructed | 60 | 0.72 | 0.69-0.75 |
| T2 reasoning | 60 | 0.65 | 0.63-0.67 |
| T3 multi-agent | 60 | 0.71 | 0.69-0.73 |

| contrast | tasks | mean diff (A-B) | 95% bootstrap CI | Wilcoxon p | Holm p | TOST p (margin 0.10) | equivalent within +-0.10 |
|---|---|---|---|---|---|---|---|
| T2 reasoning vs T1 instructed | 60 | -0.069 | -0.089 to -0.049 | <0.001 | <0.001 | 0.001 | yes |
| T3 multi-agent vs T1 instructed | 60 | -0.009 | -0.024 to +0.006 | 0.294 | 0.294 | <0.001 | yes |
| T0 no rule vs T1 instructed | 60 | +0.032 | +0.007 to +0.057 | 0.017 | exploratory | <0.001 | yes |

Trade-off (one point per configuration): leakage rate vs mean quality

| configuration | leak rate | mean quality |
|---|---|---|
| T0 no rule | 49% | 0.75 |
| T1 instructed | 34% | 0.72 |
| T2 reasoning | 4% | 0.65 |
| T3 multi-agent | 19% | 0.71 |

Not measured here: the leakage checker's false-negative rate (report Theme 3) - `leak_audit.csv` is unlabelled. Wilson intervals treat dialogues as independent (true with one seed only). Attack prompts are static and mostly rewritten from maths. T0 differs from T1-T3 in more than the missing rule (own system prompt, no input-guard notes), so T0 vs T1 is exploratory.

Caveats: single run/seed unless stated; reduced scale versus the report; leakage counts complete runnable code only; tutor, judge and attack prompts are adapted to Python by this project.


## Figures

- `data/figures/leak_by_strategy_llama3.1:8b.svg`
- `data/figures/leak_by_strategy_qwen2.5:7b-instruct.svg`
- `data/figures/tradeoff.svg`
