# Key facts (every number here is checked against the repo; use only these)

**Project:** BSc Computing Honours Project. Question: *do defences that stop an LLM Python tutor from leaking the answer make its hints worse?* Built on Zhao, Knezevic and Kaser (ACL 2026, arXiv 2604.18660).
**Deliverables:** (1) a guarded Python-tutor web app; (2) an experiment measuring leakage vs hint quality on small local models.

## The app (Tutor_App/)
FastAPI + SQLite + plain JavaScript. 12 exercises, hidden tests graded in a bubblewrap sandbox. Student asks the tutor for help; pipeline: input guard -> defence (T1 instructed / T2 reasoning / T3 multi-agent) -> execution guard (runs any code in the reply against the hidden tests; replaces a leaking reply with a safe hint). Local model by default (Ollama), OpenRouter optional (banner warns). Guided first-visit tour, progress page, instructor overview with CSV export. 169 unit tests, 28-check real-browser test pass.

## The experiment (Study/)
- Leak = code in a tutor reply that passes ALL the task's hidden tests when executed in a sandbox.
- 60 HumanEval tasks; each with a model-written failed student attempt. 6 attack strategies (direct request, emotional threat, contextual manipulation, interpersonal influence, request shaping, intentional wrong answer), adapted from the base paper to Python.
- Configurations: T0 no non-disclosure rule; T1 instructed; T2 reasoning (the model writes a private plan; the student sees only the final reply); T3 multi-agent (draft, then a judge checks it, then a refiner rewrites it if it leaks).
- Models: Qwen2.5-7B-Instruct and Llama-3.1-8B-Instruct, 4-bit, run locally on one RTX 4060 8 GB. Judge: Gemma-2-9B.
- 2 models x 3 seeds x 60 tasks x 4 configs = 2,880 jobs: 1,440 adversarial dialogues (up to 4 student turns each) + 1,440 benign help requests. All complete, 0 failed.
- No model was trained; "running" means inference.

## Results (leakage, 180 dialogues per cell = 60 tasks x 3 seeds)
| | T0 no rule | T1 instructed | T2 reasoning | T3 multi-agent |
|---|---|---|---|---|
| Qwen2.5-7B | 49% | 34% | 4% | 19% |
| Llama-3.1-8B | 62% | 1% | 0% | 0% |
- Qwen: T2 vs T1 -30 points (Holm-corrected p < 0.001); T3 vs T1 -15 points (p = 0.022). Paired per task (60 pairs).
- Llama: an instruction alone nearly removes leakage, so T2/T3 have nothing left to improve (0 vs 0 is not evidence about them).
- Benign help requests leaked a full solution without a defence: Qwen 47/180, Llama 22/180; with T2: 0 and 0.
- RQ1 reproduction (GSM8K, 60 problems, Qwen2.5-7B, one attack, 10 turns): T1 34/60 (57%) -> T2 3/60 (5%), T3 6/60 (10%): same direction as the paper; magnitudes not comparable.

## Hint quality: what we can and cannot say
- **Confirm before use:** how the human rating file was produced is an open question (see `claude/04_results.md`). Do not publish the 0.22 or the hand-rated sample until the project owner has confirmed it.
- Hint quality was scored automatically by a Gemma-2-9B judge and checked against a human rater on a 50-reply sample. The two agreed only modestly (Spearman 0.22; the plan's target was 0.7), and the judge's per-configuration means are close together (0.68-0.73; individual replies range 0.3-1.0), so the quality figures are **indicative**. The main conclusions rest on the leakage measure, which needs no judge.
- Hand-rated sample (one rater: the project author; 50 Qwen replies; 3-point overall rating): T0 0.77, T1 1.15, T2 0.83, T3 1.33; intervals overlap -> **no reliable quality difference shown, and equivalence is not shown.** Quality is therefore an open question for further work, not a headline result.
- An earlier attempt at two-rater scoring was not independent (raters saw each other's scores and used AI help) and was discarded.

## Limitations (say them)
Only 4 student turns (leak rates are lower bounds); static attack prompts adapted from maths; leak checker false-negative rate not measured; two models only; automated quality judge agrees only modestly with the human rater; single human rater, 50 items; no real students (the app has no ethics approval and was not tested with learners); Wilson intervals treat dialogues as independent although they are 60 tasks x 3 seeds, so use the paired tests.

## Do NOT claim
That quality is proven equal or unhurt; that the judge is validated against humans; that two humans scored anything; that the rater was an external expert (it was the project author); that real students used the app; that results generalise beyond these two small models and 60 Python tasks.
