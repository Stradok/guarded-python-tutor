# 01 — Status board

Last updated: 2026-11-30 (PKT), after adding raw results, logs and the prototype record. **Update this file whenever a row changes** (date + who). Moving to another computer: read `17_new_pc_setup.md` first.

## Deliverable status
| Item | State | Evidence |
|---|---|---|
| Tutor web app (FastAPI + SQLite + vanilla JS; Ollama or OpenRouter) | **Built, tested locally** (169 tests; browser E2E 28/28 on 2026-11-24). Not deployed, not used by students, no ethics approval | `Tutor_App/` |
| First-visit guided tour (8 steps, 9 for instructors) | Done | `Tutor_App/static/tour.js` |
| Study harness (v2), statistics, judge, analysis, power-cut-safe records | Built; 37 tests | `Study/` |
| Full study: Qwen2.5-7B + Llama-3.1-8B x seeds 0-2 | **Done 2026-11-22** (6 units complete, 0 failed jobs, scored, judged, analysed, figures) | `Study/data/RESULTS_SUMMARY.md`, `04_results.md` |
| RQ1 GSM8K reproduction (reduced scale) | Done | `Study/gsm8k_repro/RESULTS.md` |
| Quality judge check against a human | **Needs confirmation (2026-11-30):** the rating file holds values the page could not record (`04_results.md`). As recorded on 2026-11-24: **one rater** (project author), 50 v2 replies, 3-point overall rating, Spearman 0.22 (plan target 0.7), so judge-based quality is **indicative**. An earlier two-rater attempt was discarded (not independent, AI-assisted); its files are not in git. A second rater needs supervisor/ethics agreement first | `Study/data/human_scoring_v2_overall/`, `04_results.md` |
| Prototype submission folder | Built 2026-11-25: app + report, 169 tests passed on the copy | `19_prototype.md`, `Prototype/`, `Prototype.zip` |
| Demo video | Built: 6 min 5 s, 1920x1080, AI voice (ElevenLabs), captions. Check the module's video rules before submitting | `media/output/project_demo.mp4`, `media/output/narration.md` |
| Final report plan | Written from the module instructions | `16_final_report_plan.md` |
| Leak-checker false-negative audit (30 per configuration) | **Not done** (human task, 120 items) | `Study/data/pilot_v1/leak_audit.csv` |
| Ethics Decision Tool on GCU Learn | **Not completed yet** (should precede the work: tell the supervisor) | `14_ethics_checklist.md`, `16_final_report_plan.md` |
| Choose the defence the app uses by default; deployment | Not started (`.env.example` sets `DEFENCE=reasoning`; the owner has not made an evidence-based choice yet) | — |
| Final report (9,000-11,000 words) | Not started; the student writes it. Due Fri 9 Apr 2027 15:00 | `16_final_report_plan.md`, `12_report_support.md` |

## Immediate next steps (owner)
0. Confirm how `Scored_Human_A.csv` was produced. If it is not your own blind rating, remove the 0.22 and the hand-rated sample from the results, key facts and video, or redo the rating.
1. Complete the Ethics Decision Tool and keep the outcome; ask the supervisor about it, the second rater, SDG alignment and the GenAI declaration.
2. Fill name/ID and the AI-assistance section in `Prototype/PROTOTYPE_REPORT.md` for any copy you submit (do not commit personal IDs to this public repo).
3. Collect interim-report feedback (needed for "Improvements since Interim Report").
4. Label the leak audit; decide the default defence.
5. Write the report, starting with the Execution chapter.

## Repository
`https://github.com/Stradok/guarded-python-tutor` (**public**). Raw results and cleaned log copies are in git. Private coursework material and secrets are not (see `20_project_record.md`).
