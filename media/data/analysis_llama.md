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
