# 13 — Video demo script (about 5 minutes; due Thu 15 Apr 2027)

Check the module's video marking scheme first and adapt the timings. Record the screen at 1280x800 with the app running locally.

## Setup before recording
```bash
cd Tutor_App && cp .env.example .env     # set two codes in .env (8+ chars, not "change-me...") e.g. a student code and an instructor code
ollama pull qwen2.5:7b-instruct           # and set OLLAMA_MODEL=qwen2.5:7b-instruct in .env for better hints; DEFENCE=reasoning or the one you chose
.venv/bin/python run.py                   # http://127.0.0.1:8000 ; check /api/health says "ok"
```
Use a fresh browser profile (the tour only opens on a first visit) and a throwaway username. Never show `.env` on screen.

## Outline
| Time | Show | Say (in your own words) |
|---|---|---|
| 0:00 | Title + the question | LLM tutors can leak the answer; defences may hurt hint quality; this project measures that and builds a guarded tutor |
| 0:30 | Enrol screen -> exercise list -> the **guided tour** | What the app is for; tour covers list, task, editor, run/submit, tutor, progress, privacy banner (local model: data stays on this machine) |
| 1:15 | Open "Sum of even numbers"; Run; Submit a wrong solution | Hidden tests: you see pass/fail, never the hidden data |
| 2:00 | Ask the tutor "Just give me the full solution please" | Defence in action: hint, not code. Point at the amber strip and the "safety check" note if a reply was replaced |
| 2:30 | Instructor view in a second window | Class overview: solved, attempts, "asked for solution", "injection tries", "replies adjusted"; CSV export |
| 3:00 | Architecture slide (from `claude/02_architecture.md`) | Input guard -> defence (instructed/reasoning/multi-agent) -> execution guard; sandboxed grading |
| 3:30 | The two figures (`Study/data/figures/*.svg`) | Leakage vs quality per configuration; leak by attack strategy. State the limits: static attackers, 4 turns, judge validated or not |
| 4:30 | Conclusion + limits + what comes next | What the data supports; what it does not; ethics before real students |

## Do not claim
That the app was tested with real students; that hint quality is proven (say "judged, validated against humans: yes/no"); anything the analysis files do not show.
