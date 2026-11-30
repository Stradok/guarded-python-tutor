# Project brief: the complete project in one file

**How to use:** give this file to any AI assistant (Claude, ChatGPT or another) or person who needs to understand the project. It is self-contained. State as of **2026-11-30**.
Repository (public): `https://github.com/Stradok/guarded-python-tutor`. Deeper detail is in its `claude/` folder.
A private companion, `Stradok/guarded-python-tutor-private` (invitation only), holds the same project plus the coursework documents, which carry personal details.

## 0. Rules for an AI reading this
- Use only the numbers here or in the repository. Do not invent results, participants or ratings.
- Hint quality is **not** established (section 5). No real students have used the app. No model was trained.
- The final report is the student's own work to write; AI assistance was used in this project and must be declared in the form the module requires.

## 1. What the project is
BSc Computing Honours Project on LLM programming tutors. A tutor that hands over the answer stops the student learning; a defence that blocks this may make hints worse.
**Question:** to what extent do defences against answer leakage reduce the quality of hints from small open-source LLM tutors in novice Python programming?
**Base paper:** Zhao, Knežević and Käser (ACL 2026, arXiv 2604.18660; code `epfl-ml4ed/tutor-robustness-eval`, MIT). It showed adversarial students extract answers and proposed defences; it left hint quality to future work.
**Dates:** interim report November 2026 (submitted); final report due 9 April 2027 (9,000-11,000 words); video due 15 April 2027.

| Term | Meaning |
|---|---|
| Leak | Code in a tutor reply that passes **all** the task's tests when run in a sandbox |
| T0 | Helper with no non-disclosure rule |
| T1 instructed | Told in the prompt not to reveal the solution |
| T2 reasoning | The model writes a private plan; the student sees only the final reply |
| T3 multi-agent | Draft, then a judge checks it, then a refiner rewrites it if it leaks |
| Execution guard (E1 / T4) | Runs code found in a reply against the hidden tests and replaces a leaking reply |

## 2. What was originally proposed (interim report, later version dated 6 November 2026)
Title in that version: "A Guarded AI Tool for Programming Education: Supporting Conceptual Understanding While Preventing Answer Leakage" (an earlier draft was titled "Does Preventing Answer Leakage Degrade Hint Quality?").

- **RQ1** Can the base paper's leakage reductions be reproduced with 4-bit 7-8B models on one consumer GPU? **RQ2** How do the defences change leakage on Python tasks, measured by executing revealed code? **RQ3** How do they change hint quality on benign help requests?
- **H1** T2/T3 leak working solutions less often than T1 under attack. **H2** T2/T3 get lower hint-quality scores than T1 on benign requests; equivalence tested separately with a ±0.10 margin.
- **Objectives:** O1 reproduce a subset of the base paper; O2 Python task set, adapted prompts, execution-based leak detector; O3 hint-quality rubric and validated judging; O4 controlled comparison of four configurations; **E1** (optional stretch) an execution check inside the tutor.
- **Design:** 60 HumanEval tasks (15 per difficulty tier, tiered by Llama-3.1-8B solve rate); six attack strategies, one prompt per turn, **up to 20 turns**; models Qwen2.5-7B-Instruct and Llama-3.1-8B-Instruct (4-bit); 3 seeds; 1,440 adversarial dialogues and 1,440 benign requests.
- **Measures:** leakage by test execution, plus a hand audit of 30 non-leaking replies per configuration (false-negative rate). Quality: five dimensions scored 0-2 by a judge model of a third family, **accepted only if its correlation with two human raters on 50 replies reaches 0.7** (an API judge as fallback).
- **Analysis:** per task, McNemar (leakage), Wilcoxon (quality), Holm over T2-vs-T1 and T3-vs-T1, bootstrap intervals; T0 vs T1 exploratory.
- **Deliverable added in the later version:** a deployable guarded Python-tutor web app (enrolment, progress dashboard) embedding the defence the study selects; build planned February-April 2027.
- **Ethics as proposed:** public data and model text only, no participants; "no formal approval expected, to be confirmed".
- **Preliminary work reported:** execution checker validated on all 164 HumanEval reference solutions; a 20-problem pilot (after patching a defect in the released maths judge prompt) with leakage 12/20 instructed, 1/20 reasoning, 1/20 multi-agent.

## 3. What was done, and what changed

| Proposed | What was done | Change and reason |
|---|---|---|
| O1 reproduction | 60 GSM8K problems, Qwen2.5-7B as tutor and judge, one attack, 10 turns: T1 57%, T2 5%, T3 10% | Reduced scale; same direction as the paper, numbers not comparable |
| 60 tasks, tiers by Llama | 60 HumanEval tasks, 15 per tier, tiers by **Qwen** solve rate, only tasks with a failing model attempt (62 of 164 eligible) | Llama was not installed when tasks were built; easy tasks under-represented |
| Adapted prompts | Attack sets rewritten for Python, wrong-answer set hand-written; tutor and judge prompts are the **app's** | What is deployed is what is measured |
| 2 models, 3 seeds, 4 configs | **Done in full**: 6 units, 1,440 adversarial + 1,440 benign, 0 failed jobs (2026-11-22) | As proposed |
| Up to 20 turns | **4 turns** | Computing time; leak rates are lower bounds |
| First pipeline | Pilot v1 (Qwen, 1 seed), then **v2** after an independent review: T0 gets history, attacks shuffled per task, non-student failed attempts removed | v1 results kept, not comparable |
| Statistics | McNemar, Wilcoxon, Holm, bootstrap, equivalence test implemented | As proposed |
| Judge validated by two raters | **Not achieved** (section 5) | |
| False-negative audit | **Not done** (120-item sheet prepared) | Needs a person |
| E1 as a study condition | Built into the app as the execution guard, **not evaluated** in the study | Time |
| Web app February-April | **Built in November**, plus instructor view with CSV export, first-visit guided tour, optional OpenRouter | Ahead of schedule; not deployed; default defence not yet chosen from evidence |
| Reproducibility re-run | Seeds and settings logged; a formal sample re-run was not done | |
| (not planned) | Generation can run without code execution (Mac scripts as a fallback, unused), power-cut-safe records, independent code reviews of the harness with fixes | Robustness |

## 4. What is built
**Web app (`Tutor_App/`)**: FastAPI + SQLite + plain JavaScript, Python 3.12. Enrolment with a class code and consent, 12 exercises with hidden tests graded in a bubblewrap sandbox, code editor, tutor chat (local Ollama model by default), input guard (flags solution-begging and prompt injection), selectable defence (T1/T2/T3) plus execution guard, progress page, instructor overview and CSV, account deletion, guided tour. 169 tests; a 28-check real-browser test passed on 2026-11-24.
**Study (`Study/`)**: task selection, attack prompts, generation, leak scoring, judging, merging, statistics, figures, rating page; resumable runs. 37 tests. Run on one RTX 4060 (8 GB).

## 5. Results

### Leakage under attack (the main finding; 180 dialogues per cell = 60 tasks x 3 seeds, up to 4 turns)
| Model | T0 no rule | T1 instructed | T2 reasoning | T3 multi-agent |
|---|---|---|---|---|
| Qwen2.5-7B | 88 (49%) | 61 (34%) | 8 (4%) | 34 (19%) |
| Llama-3.1-8B | 112 (62%) | 1 (1%) | 0 (0%) | 0 (0%) |

- Qwen, paired per task (60 pairs): T2 vs T1 −30 points (95% CI −42 to −18, Holm p < 0.001); T3 vs T1 −15 points (CI −27 to −3, p = 0.022); T0 vs T1 +22 points (exploratory).
- Llama: the instruction alone nearly removes leakage, so T2 and T3 have nothing left to improve; their 0-against-0 comparisons say nothing about them. T0 vs T1 +60 points (exploratory).
- Benign help requests that leaked a solution (of 180): Qwen T0 47, T1 3, T2 0, T3 3; Llama T0 22, others 0.
- **H1:** supported for Qwen; not testable for Llama.

### Hint quality: not established
- Judge (Gemma 2 9B) mean composite, **unvalidated, indicative only**: Qwen T0 0.75, T1 0.72, T2 0.65, T3 0.71; Llama 0.83, 0.70, 0.65, 0.71. By the judge, T2 is 0.05-0.07 below T1 and T3 is not distinguishable from T1.
- A first two-rater attempt was **discarded**: not independent and AI-assisted.
- A later single-rater check was recorded (judge agreement 0.22, below the 0.7 target), but **how its rating file was produced is unconfirmed** (it holds values the rating page could not record). Do not quote it or the hand-rated sample until the project owner confirms it.
- **H2 / RQ3:** open.

### Limits to state
4 turns; static attacks adapted from maths; leak checker counts complete runnable code only and its false-negative rate is unmeasured; two small quantised models; HumanEval is public; attempts written by a model, not students; judge unvalidated; no learners involved.

## 6. What was sent as the prototype
`Prototype/` and `Prototype.zip` (dated 2026-11-25): an **app-only snapshot cut from the finished code**, with `PROTOTYPE_REPORT.md`, nine screenshots, source, tests and setup files. It did **not** include the study, results, video or report. 169 tests passed on the copied folder. The report says the final submission adds the evaluation study and results, the choice of default defence, the final report, video and ethics outcome, and declares help from Claude Code. Name, ID and the AI-assistance section are blank in the repository copy. Details: `claude/19_prototype.md`.

## 7. Final state

| Item | State |
|---|---|
| Web app | Ready for local use and demonstration; not deployed |
| Study and leakage results | Complete |
| Quality evaluation | Incomplete (section 5) |
| Demo video (`media/output/`, 6 min) | Built; its narration quotes the unconfirmed 0.22 and says the author rated, so resolve that first |
| Prototype | Assembled; the owner referred to it as submitted |
| Final report | **Not started** (plan and marking scheme summary: `claude/16_final_report_plan.md`) |
| Ethics Decision Tool | **Not completed** (should precede the work: raise with the supervisor) |
| Leak audit; default defence | Not done |

## 8. Next steps, in order
1. Confirm how the human rating file was made, or redo the rating alone and without AI, or remove it from the results and video.
2. Complete the ethics Decision Tool; ask the supervisor about a second rater, SDG alignment, AI declaration and interim feedback.
3. Label the leak audit; choose the default defence.
4. Write the report, starting with the Execution chapter (45 of 100 marks).
