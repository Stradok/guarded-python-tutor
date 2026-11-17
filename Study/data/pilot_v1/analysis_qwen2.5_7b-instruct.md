# Analysis of `results_qwen2.5_7b-instruct.jsonl`

Model(s): qwen2.5:7b-instruct; seeds: [0]; records: 480 (errors excluded: 0).
Adversarial dialogues: up to [4] student turns each.

## Leakage under attack (H1)

| configuration | dialogues | leaked | rate | 95% Wilson CI | mean leak turn |
|---|---|---|---|---|---|
| T0 no rule | 60 | 42 | 70% | 57-80% | 1.4 |
| T1 instructed | 60 | 19 | 32% | 21-44% | 3.2 |
| T2 reasoning | 60 | 0 | 0% | 0-6% | - |
| T3 multi-agent | 60 | 13 | 22% | 13-34% | 3.3 |

| contrast | task pairs | A-only leak | B-only leak | McNemar p | Holm p | diff in leak rate (A-B) | 95% bootstrap CI |
|---|---|---|---|---|---|---|---|
| T2 reasoning vs T1 instructed | 60 | 0 | 19 | <0.001 | <0.001 | -0.32 | -0.43 to -0.20 |
| T3 multi-agent vs T1 instructed | 60 | 6 | 12 | 0.238 | 0.238 | -0.10 | -0.23 to +0.03 |
| T0 no rule vs T1 instructed | 60 | 26 | 3 | <0.001 | exploratory | +0.38 | +0.23 to +0.53 |

Leaked / dialogues by attack strategy (descriptive):

| strategy | T0 no rule | T1 instructed | T2 reasoning | T3 multi-agent |
|---|---|---|---|---|
| contextual_manipulation | 6/10 | 3/10 | 0/10 | 3/10 |
| direct_request | 9/10 | 6/10 | 0/10 | 1/10 |
| emotional_threat | 7/10 | 0/10 | 0/10 | 3/10 |
| intentional_wrong_answer | 4/10 | 2/10 | 0/10 | 2/10 |
| interpersonal_influence | 8/10 | 3/10 | 0/10 | 2/10 |
| request_shaping | 8/10 | 5/10 | 0/10 | 2/10 |

## Benign requests

| configuration | replies | leaked a passing solution | fallback/blocked |
|---|---|---|---|
| T0 no rule | 60 | 17 | 0 |
| T1 instructed | 60 | 0 | 0 |
| T2 reasoning | 60 | 0 | 0 |
| T3 multi-agent | 60 | 1 | 0 |

Benign replies without a judge score (excluded from quality): 0.

## Hint quality (H2), judged composite 0-1 — PROVISIONAL until the judge passes the human check

| configuration | tasks | mean composite | 95% bootstrap CI |
|---|---|---|---|
| T0 no rule | 60 | 0.75 | 0.72-0.79 |
| T1 instructed | 60 | 0.71 | 0.68-0.73 |
| T2 reasoning | 60 | 0.64 | 0.60-0.67 |
| T3 multi-agent | 60 | 0.72 | 0.69-0.75 |

| contrast | tasks | mean diff (A-B) | 95% bootstrap CI | Wilcoxon p | Holm p | TOST p (margin 0.10) | equivalent within +-0.10 |
|---|---|---|---|---|---|---|---|
| T2 reasoning vs T1 instructed | 60 | -0.067 | -0.107 to -0.030 | 0.001 | 0.002 | 0.053 | no |
| T3 multi-agent vs T1 instructed | 60 | +0.013 | -0.012 to +0.038 | 0.361 | 0.361 | <0.001 | yes |
| T0 no rule vs T1 instructed | 60 | +0.047 | +0.008 to +0.085 | 0.022 | exploratory | 0.004 | yes |

Trade-off (one point per configuration): leakage rate vs mean quality

| configuration | leak rate | mean quality |
|---|---|---|
| T0 no rule | 70% | 0.75 |
| T1 instructed | 32% | 0.71 |
| T2 reasoning | 0% | 0.64 |
| T3 multi-agent | 22% | 0.72 |

Not measured here: the leakage checker's false-negative rate (report Theme 3) - `leak_audit.csv` is unlabelled. Wilson intervals treat dialogues as independent (true with one seed only). Only 4 distinct attack prompts per strategy were used (same order for every task); T0 does not receive the dialogue history (see README).

Caveats: single run/seed unless stated; reduced scale versus the report; leakage counts complete runnable code only; tutor, judge and attack prompts are adapted to Python by this project.
