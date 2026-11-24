# 01 — Status board

Last updated: 2026-11-22 22:00 PKT (by the Linux-machine Claude). **Update this file whenever a row changes** (date + who).

Owners: **Linux** = the owner's desktop (RTX 4060 8 GB, bubblewrap available) · **Mac** = the MacBook Air running generation · **Human** = the project owner / raters.

## Deliverable status
| Item | State | Owner | Evidence |
|---|---|---|---|
| Tutor web app (FastAPI + SQLite + vanilla JS; Ollama or OpenRouter) | **Built, tested locally** (169 tests, 28-check browser E2E). Not deployed. No ethics approval. | Linux | `Tutor_App/` |
| App UI redesign | Done 2026-11-15 | Linux | `Tutor_App/static/` |
| First-visit guided tour in the front end (8 steps, replay via nav "Tour") | Done 2026-11-17; browser E2E 28/28 | Linux | `Tutor_App/static/tour.js`, `scripts/e2e_browser.py` |
| Execution guard (E1 mechanism) in the app | Built; not evaluated as the report plans | Linux | `Tutor_App/app/tutor/defences.py` |
| Study harness (v2 pipeline), stats, judge, analysis | **Built and tested** (23 tests, incl. power-cut safety) | Linux | `Study/` |
| Pilot run v1 (Qwen2.5-7B, 1 seed, 4 turns, 60 HumanEval tasks) | Done; pre-fix pipeline | Linux | `Study/data/pilot_v1/`, `04_results.md` |
| RQ1 GSM8K reproduction (60 problems, Qwen2.5-7B) | Done (reduced scale) | Linux | `Study/gsm8k_repro/RESULTS.md` |
| **Full-scale generation (v2): Qwen2.5-7B + Llama-3.1-8B x seeds 0-2** | **DONE 2026-11-22 21:41 PKT** on the Linux PC (all 6 units COMPLETE, 0 failed jobs, scored, judged, analysed, figures). Results in `04_results.md` section A2 and `Study/data/RESULTS_SUMMARY.md`. Quality numbers stay provisional until the judge is validated. The MacBook is not needed. | Linux | `Study/data/RESULTS_SUMMARY.md`, `04_results.md` |
| Leak scoring of raw results | Part of the chain (runs after each unit); Mac output, if any, is scored the same way | Linux | `Study/score_leaks.py` |
| Judge scoring (Gemma 2 9B) of benign replies | v1 done; v2 is part of the chain | Linux | `Study/judge_quality.py` |
| **Judge validation against humans** | **Done as a single-rater check 2026-11-24** (author, 50 fresh v2 replies, Spearman 0.22, plan target 0.7), so quality results are indicative; the first two-rater attempt was discarded (not independent, AI-assisted). A second independent rater on `Study/data/human_scoring_v2/human_B.csv` is optional and would strengthen it. Old text: **NOT DONE — needs humans** (sheets exist for v1 replies; **use `Study/tools/score_sheet.html`**, an offline page that loads a sheet, saves progress and exports the CSV) | Human | `Study/data/pilot_v1/human_scoring/` |
| Leak-checker false-negative audit (30 per configuration) | **NOT DONE — needs a human** (120 items ready; same `score_sheet.html`, it switches to yes/no mode) | Human | `Study/data/pilot_v1/leak_audit.csv` |
| Choose the defence the app embeds; set it as default; deploy | Not started (after the study) | Human + Linux | — |
| Ethics screening / privacy notice for real students | Not started | Human | — |
| Final report (10k words) and video | Not started; support material written (`12_report_support.md` evidence map and decision rules, `13_video_demo_script.md`, `14_ethics_checklist.md`); figures via `Study/make_figures.py` | Human | — |

## Immediate next steps
0. (Done 2026-11-17) the repo was pushed. Newer work since then (chain scripts, scoring tool, figures, docs) is committed only when the owner approves.
1. (Done) push this folder to the GitHub repo `https://github.com/Stradok/guarded-python-tutor` (private; follow the checklist in `08_security_privacy.md` first) and give the Mac user access. **Nothing has been committed or pushed yet.**
2. (Done 2026-11-22) the study chain finished; `04_results.md` updated. The Mac fallback is not needed.
3. Owner: decide whether to commit the results (one commit: results, analysis, figures, new scripts, docs) and whether to make the repo private.
4. Human (anytime, in parallel): score the 50-item sheets `Study/data/pilot_v1/human_scoring/human_A.csv` / `human_B.csv`, then `judge_quality.py validate`.

## Open questions for the Human
- Name form to use in the report/video. Ethics screening outcome. Where the LLM is hosted if the app is deployed. A second human rater (the report says one agreed with the supervisor).
