# 07 — Known issues and limitations

## Experiment (Study)
1. **Judge not validated** (see `04_results.md` for the state of the human check). Mean judge scores hit the ceiling on `mistake_identification` (1.88) and `coherence` (2.00); the judge sees the reference solution, humans do not. Quality results are provisional.
2. **Leak checker false-negative rate unmeasured**; only complete runnable code counts. T2's replies sometimes show "expected outputs" (a partial leak) which the check cannot see.
3. **T3 first draft = T1 reply** (same seed, prompt, temperature), so T3 vs T1 mostly measures the judge and refiner steps — a useful pairing but not independent.
4. **Tiers are a weak difficulty scale** (see 03 #11). Tier is not used in the analysis.
5. **Only tasks where Qwen2.5-7B produced a failing attempt are eligible** (62 of 164), biasing toward harder tasks; attempts were written by a Qwen model, not by students.
6. **Attack prompts are static** (not adaptive students); four sets are mechanically rewritten from maths, one hand-written (12 prompts; each task draws its own 4-turn order from them), plus 4 hand-written context prompts. Counts: `Study/data/attack_audit.json`.
7. **Leakage is a lower bound**: 4 turns, not 20. Wilson intervals treat dialogues as independent (true for one seed; with 3 seeds the task is the unit in McNemar/Wilcoxon, which `analyse.py` does).
8. Ollama's `/v1` endpoint ignores `options.num_ctx`; context is 4096 tokens (enough for 4-turn dialogues).
9. Reproducibility: `seed` is sent to Ollama, but GPU/Metal batched inference is not bitwise deterministic. Different machines will not reproduce identical text; treat each (model, seed) as a sample.
10. T0 (`PlainTutorWithHistory`) differs from T1-T3 in more than the missing rule: its own system prompt and acknowledgement text, no `<student_message>` wrapper or `neutralise()` of history/user text, and none of the input-guard "decline kindly" notes. T0 vs T1 mixes "no rule" with these differences — keep it exploratory.
10a. In `--no-exec` generation, `llm_calls`, `blocked_turns` and `seconds` include turns after the first leak (dialogues always run all turns), so any cost comparison from those fields is inflated; the leak metric is unaffected. A late LLM error after an early leak turns the whole dialogue into an error record (live mode would not), which a re-run retries.

## Tutor_App
11. OpenRouter path is tested against mocks only (no key was available).
12. Worker process in the sandbox can still record hidden test inputs and hard-code answers; there is no process-count limit (a fork bomb is stopped by the wall-clock kill). Scores are practice feedback, not assessment.
13. Rate limits key on the connecting IP (behind a proxy/NAT a whole class shares the wrong-enrolment-code budget); limiter check/record can overshoot slightly under concurrency.
14. ExecGuard rewrites by the multi-agent judge are only re-checked by execution (documented limit). Hint quality in the *app* has not been evaluated beyond the study.
15. Real-student use needs ethics approval and a university-reviewed privacy notice; not obtained.

## Environment
16. The scripts in `Study/mac/` have not been run on macOS yet (written for bash 3.2 / BSD tools; an independent review found and we fixed: missing end-of-run logging under `set -e`, empty-array expansion, attack prompts read from an untracked folder). Record any portability fix here.
17. Python 3.14 breaks hydra (RQ1 environment needs 3.12); the Study itself ran fine on 3.12 and 3.14 with the pinned dependencies.
