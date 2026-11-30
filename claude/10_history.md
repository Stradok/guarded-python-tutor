# 10 — What we did (history)

A chronological account, so nobody has to reconstruct the project from commits. Dates are 2026 unless stated.

## Background (before the app)
- **Early Nov — interim report.** Research question, hypotheses, method and plan were written and submitted. A **20-problem pilot** of the base paper's pipeline on a local RTX 4060 (Qwen2.5-7B Q4_K_M via Ollama) found a defect in the released GSM8K judge prompt (a template-name mismatch meant the judge never saw the true answer); a four-line patch fixed it. After patching: baseline 12/20 conversations leaked, reasoning 1/20, multi-agent 1/20. The report also validated an execution-based leak checker on all 164 HumanEval canonical solutions (all pass, no stub passes) in a bubblewrap sandbox.

## 2026-11-12 to 11-14 — the tutor web app
- Asked to "implement the complete project": built the guarded Python-tutor app from scratch (FastAPI, SQLite, vanilla JS), modular so Ollama or OpenRouter can be switched by `.env`.
- Pieces: 12 exercises with hidden tests; bubblewrap sandbox; three defences (instructed, reasoning, multi-agent) plus an **execution guard**; input guard for injection/solution-begging; enrolment with consent, scrypt passwords, rate limits, strict CSP; student progress dashboard; instructor overview and CSV; account self-deletion.
- **Independent review #1 (14 findings, all material ones fixed with regression tests):** student code could read hidden tests and forge a grade (fixed by the driver/worker sandbox split); concurrent registration returned 500s; enrolment codes could be brute-forced; the leak checker missed several formats and failed open when the sandbox was down; plus rate-limit, retry and erasure issues.
- **Review #2 (partial):** the reviewer's sandbox attack testing was stopped by a safety classifier, so adversarial testing of the sandbox is still only covered by our own regression tests.
- Verified: pytest suite (165 then 169 tests), real-browser E2E with the real 3B model, a small 7B leak sanity check.

## 2026-11-14 — UI and a first small evaluation
- UI redesign (pine/paper palette, dark editor panel, tutor panel with a "hints only" strip, light/dark/mobile).
- `Tutor_App/scripts/eval_defences.py`: 12 exercises x 4 message kinds through T0-T3. 3B model: undefended 48/48 leaked, instructed 13/48, reasoning 6/48, multi-agent 2/48; with the execution guard 0/48 for all (circular) but with many generic fallbacks. Showed the trade-off qualitatively; not a result.

## 2026-11-15 — the study harness (reduced scale)
- Built `Study/`: HumanEval-based tasks (60, tiered), model-written failed attempts, Python-adapted attack prompts (six strategies), T0-T3 runs, a five-dimension rubric judge (Gemma 2 9B), and the statistics from the report's analysis plan (McNemar, Wilcoxon, Holm, bootstrap, TOST).
- Ran pilot v1 (Qwen2.5-7B, 1 seed, 4 turns) and the GSM8K reproduction (60 problems). Results: `04_results.md`.
- **Independent review #3** of the harness found real defects: Wilcoxon ties broken by floating-point noise (p-values corrected), T0 lacked dialogue history, only 4 distinct attack prompts per strategy, resume logic that hid errors, judge-validation details, non-student failed attempts. Code-only fixes were applied immediately; the rest motivated pipeline v2.

## 2026-11-17 — disk cleanup, v2 pipeline, hand-over to a MacBook, tour
- Freed disk (Docker unused images/containers/volumes, Gradle caches) after checking that a recent Postgres container's anonymous volume was protected.
- **Pipeline v2:** T0 gets history; attack prompts shuffled per task; non-student failed attempts excluded (tasks 56/60 unchanged); `--no-exec` generation so a MacBook (no bubblewrap) can run the models; `score_leaks.py` runs model-written code later on Linux; `merge_results.py`, `status.py`, Mac scripts (`Study/mac/`).
- Pilot v1 archived in `Study/data/pilot_v1/`; this `claude/` knowledge base, root `CLAUDE.md` and `.gitignore` written; repo preview checked for secrets and personal data.
- **First-visit guided tour** added to the web app (8 steps; replay from the nav "Tour" button), covered by 7 new browser checks (E2E now 28/28).

## Where we stand
See `01_status.md`. In one line: the app and the harness are built and tested; the study has pilot-scale results; the full v2 generation (two models x three seeds) goes to the MacBook, and the judge validation and leak audit need humans.

## 2026-11-22 — full study run, power-cut safety
- The owner chose to run generation on the Linux PC (MacBook became a fallback). `Study/run_all_local.sh` ran 08:21-16:41 UTC (13:21-21:41 PKT): all six units complete, 0 failed jobs; scored, judged, analysed, figures. Results: `04_results.md` section A2.
- Records made power-cut safe (fsynced appends; a half-written last line is ignored and cut on resume); tests added. Not exercised by a real power cut.

## 2026-11-22 to 11-24 — human check of the quality judge
- First attempt: two exports were byte-identical, then a second B file; the raters had seen each other's answers and used AI help, so the attempt was discarded and is not committed.
- Valid check: the author alone gave a 3-point overall rating to 50 fresh Qwen v2 replies. Judge agreement Spearman 0.22 (95% CI -0.04 to 0.46), target 0.7, so quality is indicative; leakage is the main result. Scoring page and validator gained single-rater modes.

## 2026-11-24 to 11-30 — media, video, report plan, prototype
- `media/` built (screenshots from a real run, figures, data, key facts, video prompt); the video was produced in a separate Claude session (`media/build/`, `media/output/`, narration audio in `media/Eleven_Labs/`).
- Module instructions read; `16_final_report_plan.md` written. Decision Tool not yet completed.
- `Prototype/` + `Prototype.zip` assembled for the prototype submission (app only, with a report of what is built and what the final submission adds).
- Everything pushed to GitHub and `17_new_pc_setup.md`, `18_file_inventory.md` written for the move to a new computer.

## 2026-11-30 — independent review of the late study changes, video scripts made runnable
- A fresh reviewer read the power-cut and single-rater changes. Fixed, one regression test each (study tests 25 -> 37): saved ratings leaking between sheets of the same name; finished jobs queued unsaved behind a slow one; missing or partial inputs overwriting results; run chains reporting success after failures; wrong judged file or fractional ratings accepted; a newline-terminated bad last line; figures drawn from unscored results; colons in figure file names.
- Committed merged results, analyses, figures and `tasks.json` regenerate identical with the new code. Not exercised: a real power cut, a real model run with the new save order.
- Left open on purpose: no command reproduces the 0.22 judge figure until the owner confirms how the rating file was produced (`04_results.md`).
- `media/build/` now builds from the repository (`build.sh`); a test rebuild matched the finished video's length and captions (font differs).
- Added to git for the move: raw per-unit results, cleaned copies of the run logs, the discarded ratings (labelled), the prototype record (`19`), the project record (`20`), Claude's memory note, and a start-here prompt at the top of `README.md`.
- `PROJECT_BRIEF.md` written (proposal vs what was done, results, prototype, state); out-of-date statements about scale and ratings corrected in `Study/README.md`, `03_decisions.md` and `07_known_issues.md`.
- Private companion repository `guarded-python-tutor-private` created for the coursework documents; this repository stays public and keeps `PROJECT_BRIEF.md`.
