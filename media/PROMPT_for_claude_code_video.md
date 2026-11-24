# Prompt for Claude Code: build the project demo video / presentation

Copy everything below the line into Claude Code, started inside the repo root (the folder that contains `media/`, `claude/`, `Study/` and `Tutor_App/`).

---

You are making a **demo and presentation video (about 6 minutes)** for an Honours Project: a guarded Python-tutor web app plus an experiment on whether anti-leak defences make an LLM tutor's hints worse. The audience is a university marker and a technical reader. It must look professional, explain the project clearly, and be **strictly truthful**.

## 1. Read first (in this order)
1. `media/data/key_facts.md` - the only source of numbers and claims. If a number is not there or in `media/data/*.csv`, do not use it.
2. `claude/00_overview.md`, `claude/02_architecture.md`, `claude/04_results.md` (context; if anything conflicts with key_facts.md, key_facts.md wins).
3. Look at every image in `media/screenshots/app/`, `media/screenshots/study/` and `media/figures/*.png`.

## 2. Assets you have
- App screenshots (`media/screenshots/app/`): `01_login`, `02_exercises`, `02_tour_step2`, `02_tour_tutor`, `03_failed_submit`, `04_tutor_reply` (the tutor refuses the full solution and gives a hint), `05_solved`, `06_progress`, `07_instructor`.
- Study tool screenshots (`media/screenshots/study/`): the blind human-rating page.
- Figures: `media/figures/tradeoff.png`, `leak_by_strategy_qwen.png`, `leak_by_strategy_llama.png` (+ SVG). **The trade-off figure's quality axis comes from the automated judge, whose agreement with a human rater was modest: show it only with the caption "quality axis: automated judge (indicative)", or leave it out.** Prefer drawing your own clean bar chart of leakage from `media/data/results_leakage.csv`.
- Data: `media/data/results_leakage.csv`, `results_human_sample.csv`, `results_quality_judge_indicative.csv`, `analysis_qwen.md`, `analysis_llama.md`.
- You may re-capture a live demo clip of the app: `Tutor_App/README.md` and `claude/11_how_to_run.md` explain how to run it (use a throwaway database via `DB_PATH`, throwaway codes in the environment, never read or print `.env`). `Tutor_App/scripts/e2e_browser.py` drives the UI with Playwright and records the exact flow.

## 3. Storyboard (adapt timings; about 6:00 total)
| # | Time | On screen | Narration idea (own words, plain English) |
|---|---|---|---|
| 1 | 0:00 | Title card | "Can an AI tutor refuse to give the answer without becoming a worse tutor?" |
| 2 | 0:20 | `04_tutor_reply` | The problem: students ask for the solution; a tutor that hands it over stops them learning. |
| 3 | 0:45 | Simple diagram | Why small local models: privacy, no cost, runs on one 8 GB GPU. Built on Zhao et al. (ACL 2026). |
| 4 | 1:10 | Diagram of the question | What we measure: *leakage* = code in a reply that passes all hidden tests; *hint quality*. |
| 5 | 1:40 | App tour: `01_login`, `02_tour_*`, `02_exercises`, `03_failed_submit` | The app: enrol, guided tour, exercises graded by hidden tests in a sandbox. |
| 6 | 2:20 | `04_tutor_reply`, `05_solved`, `06_progress`, `07_instructor` | Student asks for the solution, gets a hint; progress page; instructor class overview and CSV. |
| 7 | 3:00 | Pipeline diagram (draw it) | Input guard -> defence (T1 instructed, T2 reasoning, T3 multi-agent) -> execution guard that runs any code in the reply against the hidden tests. T0 = no rule, for comparison. |
| 8 | 3:30 | Experiment diagram | 60 HumanEval tasks, 6 attack strategies, 4 configurations, 2 models, 3 seeds, 4 student turns: 2,880 jobs, all complete, run locally on an RTX 4060. |
| 9 | 4:00 | Leakage bar chart | Qwen: T1 34% -> T2 4%, T3 19%. Llama: instruction alone 1%. Without a rule: 49% and 62%. Mention the paired test result for Qwen. |
| 10 | 4:40 | Short, honest slide | Say, in your own words: "Leakage was measured directly by running the code. Hint quality was scored by a small automated judge and a human sample. They agreed only partly (0.22), so we treat quality as an open question; the hand-rated sample of 50 replies shows no clear difference between the tutors." |
| 11 | 5:15 | Limitations slide | 4 turns, static attacks, two small models, one rater, no real students. |
| 12 | 5:40 | Conclusion | Defences clearly cut leakage; whether they cost hint quality is not settled; the app and harness are reproducible. Thank you. |

## 4. How to build it
- Check what is installed first (`ffmpeg -version`, Playwright, a text-to-speech option such as `piper`, `espeak-ng` or the OS voice). Do not install anything without asking me.
- Recommended: HTML slides (clean, large type, one idea per slide, consistent colours, light/dark safe) rendered frame by frame with Playwright, narration as text-to-speech or a script I can record myself, assembled with ffmpeg into `media/output/project_demo.mp4` (1920x1080, 30 fps). Also write `media/output/narration.md` (the exact words) and `media/output/captions.srt`.
- If no text-to-speech is available, produce the silent captioned MP4 plus the narration script and tell me.
- Animate simply (fade, highlight a box on a screenshot, count-up bars). No stock footage, no fake UI, no invented screenshots.
- Put new files only in `media/output/` and `media/build/`. Do not modify anything under `Study/` or `Tutor_App/`.

## 5. Honesty rules (non-negotiable)
- Use only numbers from `media/data/`. Never round up or invent. No made-up quotes, testimonials, student results or participant data.
- Say clearly: the automated judge and the human rater agreed only partly (Spearman 0.22), so quality figures are indicative; the human sample was one rater (the project author) and 50 replies; no real students used the app; results are for two small models and 60 Python tasks.
- State GenAI use truthfully: AI assistance was used to build parts of the code, analysis and this video; say so in a closing line or caption.
- Use neutral, factual wording about the judge (no drama, no spin): do not call it validated, do not describe the rater as an outside expert, and do not hide the 0.22.
- Do not blur the difference between "leakage reduced" (shown) and "quality unharmed" (not shown).

## 6. Verify before you say it is done
- `ffprobe` the MP4: length 5-7 minutes, 1920x1080, audio track present (or tell me it is silent).
- Extract 8-10 frames evenly with ffmpeg and look at them: no overflowing text, no cut-off figures, readable at 1080p.
- Check every number on screen against `media/data/key_facts.md`.
- Report what you verified and what you could not (for example, audio quality).
