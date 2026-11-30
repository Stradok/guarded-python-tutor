# 19 — The prototype submission

## What it is
`Prototype/` (and `Prototype.zip`, 58 files, about 884 KB) is an **app-only snapshot** of the guarded tutor, taken on **2026-11-25** for the initial prototype submission. On 2026-11-30 the owner referred to it as the prototype that was submitted.
It is not an earlier development stage: it was cut from the finished code base, and its `app/`, `static/`, `tests/` and `scripts/` were identical to `Tutor_App/` on 2026-11-30.

| In the folder | What |
|---|---|
| `PROTOTYPE_REPORT.md` | The report sent with it: purpose, what is built, how to run, what was checked, what the final submission adds, limitations, AI-assistance section |
| `app/`, `static/`, `run.py` | Back end (defences, input guard, sandboxed grading, database) and front end with the guided tour |
| `tests/`, `scripts/` | Automated tests and helper scripts |
| `screenshots/` | Nine screenshots of the running app |
| `README.md`, `.env.example`, `requirements*.txt`, `pytest.ini` | Setup |

**Left out:** `Study/` (experiment, data, results), `claude/`, `media/` (except the copied screenshots), `.env`, databases, the secret key, the virtual environment.

## Checked
- `python -m pytest -q` on the copied folder: **169 passed** (2026-11-25).
- `scripts/e2e_browser.py` with a real model: **28 of 28** (2026-11-24, run from the project folder).
- No secrets found in the folder; the one scan hit is the fake test string in `tests/test_llm.py`.

## Built vs what the final submission adds (state on 2026-11-30)
| Part | In the prototype | Beyond the prototype |
|---|---|---|
| Web app, three defences, execution guard, instructor view, guided tour | Yes | Choose the default defence from the evidence (not done); deployment (not done) |
| Evaluation study and results | No | Done (`04_results.md`) |
| Judge check against a human | No | Open: origin of the rating file unconfirmed (`04_results.md`) |
| Demo video | No | Built (`media/output/`) |
| Final report, ethics decision tool | No | Not started / not completed |

## Before any copy is submitted or re-sent
Fill the student name and ID and the AI-assistance section **in the copy that is sent**. Do not commit a filled-in copy: the repository is public.

## Message prepared to send with it
> Attached is the prototype of my Honours Project: a guarded Python-tutor web app. It's an LLM tutor that gives hints without handing over the answer.
> Start here: `PROTOTYPE_REPORT.md` covers what's built, how to run it, what was tested, and what the final submission adds.
> In the zip: `app/` back end (FastAPI): tutor defences, input guard, sandboxed grading, database; `static/` front end with the guided tour; `tests/` automated tests; `screenshots/`; setup files.
> To run: `pip install -r requirements.txt`, copy `.env.example` to `.env` and set two codes, then `python run.py` (needs Ollama and Linux with bubblewrap).
> The evaluation study, results and final report are part of the final submission and aren't in this folder. The code was developed with help from Claude Code (Anthropic).

## How to rebuild it
```bash
rsync -a --exclude='.venv' --exclude='.env' --exclude='/data' --exclude='__pycache__' --exclude='.pytest_cache' --exclude='*.pyc' --exclude='*.db' --exclude='secret.key' Tutor_App/ Prototype/
cp media/screenshots/app/*.png Prototype/screenshots/
python3 -m zipfile -c Prototype.zip Prototype        # remove __pycache__ folders first
```
Use `/data` with the slash: a bare `data` also drops `app/data` (the exercises). Rebuilding changes what is in the folder, so keep the submitted `Prototype.zip` if it must stay as sent.
