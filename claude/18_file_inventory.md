# 18 — File inventory (2026-11-30)

## Top level
| Path | What |
|---|---|
| `PROJECT_BRIEF.md` | The whole project in one file, to give to any AI assistant or reader |
| `README.md`, `CLAUDE.md` | Project introduction; rules and commands for Claude Code sessions |
| `.gitignore` | Keeps secrets, databases, environments, raw runs, logs and private coursework out of git |
| `Tutor_App/` | The web app (the artefact) |
| `Study/` | The experiment harness and committed data |
| `claude/` | Knowledge base (index in `claude/README.md`) |
| `media/` | Video material and the finished video |
| `Prototype/`, `Prototype.zip` | Snapshot of the app for the prototype submission (code identical to `Tutor_App/` on 2026-11-25) with `PROTOTYPE_REPORT.md` and screenshots |

## Tutor_App/
| Path | What |
|---|---|
| `run.py` | Entry point (127.0.0.1:8000) |
| `app/main.py`, `config.py`, `context.py` | App assembly, settings from environment/.env, shared objects |
| `app/routes/` `auth.py`, `exercises.py`, `instructor.py` | HTTP API |
| `app/db.py`, `security.py` | SQLite storage; scrypt passwords, sessions, rate limits |
| `app/sandbox.py`, `grading.py`, `exercises.py`, `data/exercise_data.py` | bubblewrap sandbox, grading, the 12 exercises and hidden tests |
| `app/llm/` | Provider interface; one OpenAI-compatible client (Ollama, OpenRouter); fake provider for tests |
| `app/tutor/` | `input_guard.py`, `prompts.py`, `defences.py` (T1-T3, execution guard), `leakcheck.py`, `service.py` |
| `static/` | `index.html`, `app.js`, `tour.js`, `style.css` |
| `scripts/` | `e2e_browser.py` (28 browser checks), `eval_defences.py` (early app-level evaluation), `smoke_llm.py`, `smoke_tutor.py` |
| `tests/` | 169 tests |
| `.env.example`, `requirements*.txt`, `pytest.ini`, `README.md` | Setup |

## Study/
| Path | What |
|---|---|
| `gen_attempts.py` -> `select_tasks.py` | Stages 1-2: model-written failed attempts; choose 60 tasks (already done) |
| `attacks.py`, `common.py` | Attack prompts; tasks, model client, leak check, T0-T3 builders |
| `run_study.py` -> `score_leaks.py` -> `judge_quality.py` -> `merge_results.py` -> `analyse.py` | Generate, score leaks, judge/validate quality, merge seeds, statistics |
| `records.py`, `stats.py`, `status.py` | Durable records and retries; statistics; progress |
| `make_figures.py`, `make_summary.py`, `audit_sheet.py`, `humaneval_check.py` | Figures, summary, leak-audit sheet, validated HumanEval checker |
| `run_all_local.sh` (used for the final run), `run_chain.sh`, `run_all.sh` | Chains (earlier variants kept) |
| `tools/` | `score_sheet.html` (offline rating page), `open_raters.py`, `watch_run.sh`, `stop_run.sh` |
| `mac/` | MacBook generation scripts (fallback, unused for final results) |
| `tests/` | 37 tests |
| `gsm8k_repro/` | RQ1 reproduction: `README.md`, `RESULTS.md`, patch, 60-problem subset, script |
| `data/tasks.json`, `attempts.jsonl`, `attack_*.json`, `humaneval_raw/` | Inputs |
| `data/results_<model>.scored.jsonl`, `judged_<model>.jsonl` | **Final merged results** (3 seeds each) |
| `data/analysis_<model>.md`, `RESULTS_SUMMARY.md`, `figures/` | Final analysis and figures |
| `data/pilot_v1/` | Pilot (pre-fix pipeline; not comparable), blank leak-audit sheet, first rating sheets |
| `data/human_scoring_v2_overall/` | The valid single-rater check: sheet, key, `Scored_Human_A.csv` |
| `data/human_scoring_v2/` | Blank five-question sheets for the same 50 replies (optional second check) |
| `data/raw/` | Raw per-unit results (generated, leak-scored, judged) |
| `run_logs/` | Copies of the run logs with local paths and names replaced (`logs/` itself is not in git) |
| `data/discarded_ratings/` | The discarded two-rater attempt: not evidence |

## media/
| Path | What |
|---|---|
| `output/` | `project_demo.mp4` (6:05, 1080p, captions), `narration.md`, `captions.srt` |
| `build/` | Scripts and slide HTML used to build the video |
| `Eleven_Labs/` | AI-generated narration audio (ElevenLabs "Alice"); some files are duplicates |
| `data/` | `key_facts.md` (source of facts), result CSVs, analysis copies |
| `screenshots/`, `figures/` | App and rating-tool screenshots; figures as SVG/PNG |
| `PROMPT_for_claude_code_video.md`, `README.md` | Video prompt and notes |

## claude/
00 overview · 01 status · 02 architecture · 03 decisions · 04 results · 05 plan · 06 Mac runbook · 07 known issues · 08 security/privacy · 09 glossary/references · 10 history · 11 how to run · 12 report support · 13 video script · 14 ethics checklist · 15 PC cleanup · 16 final report plan · 17 new-PC setup · 18 this file · 19 prototype · 20 project record · `memory/` Claude memory note · `prompts/` Mac prompt.
