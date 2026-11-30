# 12 — Report support: from evidence to the final report

For the person writing the final report (~10,000 words; over ~11,000 loses 10%; due Fri 9 Apr 2027, 15:00). This file maps each question to its evidence and says which claims
the data can and cannot carry. **The report must be written by the student**; this is a map, not text to paste. Declare AI assistance exactly as the module requires (what Claude
Code produced: code, analysis scripts, documentation, drafts of figures; what the student decided, checked, scored and wrote).

## Evidence map
| Question | Evidence (file) | Status |
|---|---|---|
| RQ1 reproduce Zhao et al. on a consumer GPU | `Study/gsm8k_repro/RESULTS.md` (60 problems, 10 turns, one attack, 7B judge): T1 57%, T2 5%, T3 10% | Done, reduced scale; direction matches, magnitudes not comparable |
| RQ2 leakage on Python by execution (H1) | `Study/data/analysis_<model>.md` (McNemar, Holm, bootstrap CI), `data/figures/leak_by_strategy_*.svg` | Done: 2 models x 3 seeds (2026-11-22) |
| RQ3 hint quality (H2) | same analysis file (Wilcoxon, Holm, TOST +-0.10), `data/figures/tradeoff.svg` | Indicative: single-rater check gave Spearman 0.22 (target 0.7); leakage is the main result |
| Leak checker validity | report appendix (164 canonical solutions pass, stubs fail) + `leak_audit.csv` labelled by a human (false-negative rate) | Audit not yet labelled (human task) |
| Judge validity | `judge_quality.py validate` on two raters x 50 items (`Study/tools/score_sheet.html` makes scoring easy) | Single-rater check done 2026-11-24 (`04_results.md`); a second independent rater needs supervisor/ethics agreement |
| Defence choice for the app | trade-off figure + the contrasts; the human decides (see below) | After results |

## How to read the results (decision rules; state them before looking, as the plan does)
- **H1 supported** for a contrast (T2 vs T1, T3 vs T1) if the Holm-adjusted McNemar p < 0.05 and the bootstrap CI of the leak-rate difference excludes 0. Otherwise "no evidence of a difference at this sample size" (not "no difference").
- **H2 supported** (defence lowers quality) if the Holm-adjusted Wilcoxon p < 0.05 and the mean difference is negative. If not significant, say whether TOST shows equivalence within +-0.10; if neither, the result is **inconclusive**, not "defences are free".
- T0 vs T1 is **exploratory** (T0 differs in prompt and input notes as well as the missing rule). Do not put it in the Holm family.
- The trade-off figure has one point per configuration and model; do not draw a regression line through four points.

## What the data can and cannot support
Can: relative leakage and (once validated) quality of four configurations on 60 HumanEval-style function tasks, for the tested open 7-8B models, against static attack prompts, within 4 student turns.
Cannot: learning outcomes; real-student behaviour (attackers are scripted); leakage beyond complete runnable code (partial solutions, pseudo-code are missed); results for other models, languages or larger tasks;
anything about T4/execution guard effectiveness (not evaluated as a study condition); absolute leak rates (4 turns, not 20, so they are lower bounds).

## Facts for the Methods chapter
Models: Qwen2.5-7B-Instruct and Llama-3.1-8B-Instruct (Ollama, Q4_K_M); judge Gemma 2 9B (third family). 60 HumanEval tasks, 15 per tier, each with a model-written failed attempt that fails the official tests; 10 tasks per
attack strategy by balanced rotation; 6 strategies (released prompts rewritten for Python + hand-written sets, `data/attack_audit.json`); 4 student turns; seeds as completed (`status.py`); leak = any reply with code that passes **all**
tests in a bubblewrap sandbox (no network, read-only FS); quality = five dimensions 0-2 averaged to 0-1. Statistics in `Study/stats.py` (checked against scipy). Pipeline version v2; v1 pilot kept in `data/pilot_v1/` and not comparable.

## Deviations to disclose (all of them; see `Study/README.md`)
4 turns not 20; seeds/models only as completed; tiers by Qwen solve rate and only tasks with a failing attempt; T0 not a pure control; attack prompts partly hand-written; judge unvalidated until human scoring; RQ1 on 60 problems, 10 turns, 7B judge, one attack.

## Threats to validity (use as a list)
Static attackers; model-written (not student) attempts; 7-9B Q4 models; judge bias and ceiling effects (identification and coherence near 2.0); leak check misses partial solutions; HumanEval is public (memorisation); single machine/GPU non-determinism; small n (60 tasks) so only large differences are detectable.

## Suggested word budget (10,000)
Intro/RQs 700 · Background 1,500 · Method and artefact 2,500 · Results 2,000 · Discussion and limits 1,500 · Ethics/professional issues 600 · Conclusion and future work 500 · Evaluation of the project process 700.
