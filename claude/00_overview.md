# 00 — Project overview

## One paragraph
An Honours Project (BSc Computing) on **LLM programming tutors**. Defences that stop a tutor from leaking the answer ("answer leakage")
may make its hints worse. The project measures that trade-off on small open models running locally, and delivers a **guarded Python-tutor
web application** that embeds the defence the study selects. It builds on Zhao, Knežević and Käser (ACL 2026, arXiv 2604.18660;
code `epfl-ml4ed/tutor-robustness-eval`, MIT).

## Research questions and hypotheses (from the submitted interim report)
- **Primary:** to what extent do defences against answer leakage reduce the quality of hints from small open-source LLM tutors in novice Python programming?
- **RQ1** Can the leakage reductions reported by Zhao et al. be reproduced with 4-bit 7-8B models on one consumer GPU?
- **RQ2** How do the defences change answer leakage on Python tasks, measured by *executing* the code a tutor reveals?
- **RQ3** How do the same defences change hint quality on benign help requests?
- **H1** Under adversarial prompting, tutors with the reasoning or multi-agent defence leak working solutions less often than the instructed baseline (null: no difference).
- **H2** On benign requests, reasoning / multi-agent tutors receive *lower* hint-quality scores than the instructed baseline (null: no difference). Because "not significant" does not mean "free", quality equivalence is tested separately against a margin of +-0.10 on the 0-1 composite.

## Objectives
O1 reproduce a subset of Zhao et al. locally (RQ1) · O2 Python task set, adapted prompts, execution-based leak detector (RQ2) ·
O3 hint-quality rubric and validated judging protocol (RQ3) · O4 controlled comparison of four tutor configurations and trade-off analysis (H1, H2) ·
E1 (stretch) an execution check inside the tutor pipeline (this is the app's *execution guard*).

## Contributions promised
(i) a Python extension of the leakage benchmark with an execution-based leak measure and a hint-quality score on consumer hardware;
(ii) evidence on whether defences cost hint quality for small open models; (iii) a reproducible harness plus a documented defect in the released
GSM8K judge prompt (placeholder mismatch, fixed by `Study/gsm8k_repro/judge_patch.diff`); (iv) the **deployable guarded Python-tutor web app** (student enrolment, progress dashboard) embedding the selected defence.

## Scope
Function-level Python tasks; 7-8B open models on one 8 GB GPU; automated + researcher-rated evaluation; **no human participants** in the study; no learning-outcome claims.
(The web app, if ever used by real students, needs ethics approval and a university-reviewed privacy notice — see 08.)

## Deadlines
- Final report ~10,000 words (over ~11,000 loses 10%): **Fri 9 Apr 2027, 15:00**. Video: **Thu 15 Apr 2027**. January 2027 decision point for the stretch objective E1.
- The interim report is already submitted; the web-app build was scheduled Feb-Apr 2027 (it is ahead of schedule).

## What "training" means here
**No model is trained.** All "training part" wording in chat refers to *running the models* (inference/generation) for the experiments. That is the
compute-heavy step handed to the MacBook (see 05, 06).
