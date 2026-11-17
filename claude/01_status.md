# 01 — Status board

Last updated: 2026-11-17 (by the Linux-machine Claude). **Update this file whenever a row changes** (date + who).

Owners: **Linux** = the owner's desktop (RTX 4060 8 GB, bubblewrap available) · **Mac** = the MacBook Air running generation · **Human** = the project owner / raters.

## Deliverable status
| Item | State | Owner | Evidence |
|---|---|---|---|
| Tutor web app (FastAPI + SQLite + vanilla JS; Ollama or OpenRouter) | **Built, tested locally** (169 tests, 28-check browser E2E). Not deployed. No ethics approval. | Linux | `Tutor_App/` |
| App UI redesign | Done 2026-11-15 | Linux | `Tutor_App/static/` |
| First-visit guided tour in the front end (8 steps, replay via nav "Tour") | Done 2026-11-17; browser E2E 28/28 | Linux | `Tutor_App/static/tour.js`, `scripts/e2e_browser.py` |
| Execution guard (E1 mechanism) in the app | Built; not evaluated as the report plans | Linux | `Tutor_App/app/tutor/defences.py` |
| Study harness (v2 pipeline), stats, judge, analysis | **Built and tested** (15 tests) | Linux | `Study/` |
| Pilot run v1 (Qwen2.5-7B, 1 seed, 4 turns, 60 HumanEval tasks) | Done; pre-fix pipeline | Linux | `Study/data/pilot_v1/`, `04_results.md` |
| RQ1 GSM8K reproduction (60 problems, Qwen2.5-7B) | Done (reduced scale) | Linux | `Study/gsm8k_repro/RESULTS.md` |
| **Full-scale generation (v2): Llama-3.1-8B + Qwen2.5-7B x seeds 0-2** | **NOT STARTED — assigned to the Mac** | Mac | `05_plan.md` phases P1-P4 |
| Leak scoring of the Mac's raw results | Waiting for Mac output | Linux | `Study/score_leaks.py` |
| Judge scoring (Gemma 2 9B) of benign replies | v1 done; v2 not started | Mac if >=16 GB RAM, else Linux | `Study/judge_quality.py` |
| **Judge validation: 2 human raters x 50 items, Spearman >= 0.7** | **NOT DONE — needs humans** (sheets exist for v1 replies) | Human | `Study/data/pilot_v1/human_scoring/` |
| Leak-checker false-negative audit (30 per configuration) | **NOT DONE — needs a human** (120 items ready) | Human | `Study/data/pilot_v1/leak_audit.csv` |
| Choose the defence the app embeds; set it as default; deploy | Not started (after the study) | Human + Linux | — |
| Ethics screening / privacy notice for real students | Not started | Human | — |
| Final report (10k words) and video | Not started | Human | — |

## Immediate next steps
1. Human: push this folder to the GitHub repo `https://github.com/Stradok/guarded-python-tutor` (private; follow the checklist in `08_security_privacy.md` first) and give the Mac user access. **Nothing has been committed or pushed yet.**
2. Mac: run phases P0-P4 of `05_plan.md` using the prompt in `prompts/mac_claude_prompt.md`; send back `results_to_send_*.tar.gz`.
3. Linux: `score_leaks.py` -> `merge_results.py` -> `analyse.py` (and judge if not done on the Mac).
4. Human (anytime, in parallel): score the 50-item sheets `Study/data/pilot_v1/human_scoring/human_A.csv` / `human_B.csv`, then `judge_quality.py validate`.

## Open questions for the Human
- Name form to use in the report/video. Ethics screening outcome. Where the LLM is hosted if the app is deployed. A second human rater (the report says one agreed with the supervisor).
