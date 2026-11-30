# Guarded Python Tutor: Prototype Report

**Student:** [name and ID to be completed by the student]  **Module:** Honours Project  **Folder date:** 2026-11-25

## 1. What this folder is
A runnable snapshot of the **guarded Python-tutor web application**, the software artefact of the project. It was taken on 2026-11-25 from the project code base. The evaluation study (experiment code, data, results, figures), the final report and the video are **not** in this folder; see section 5.

**Project question:** do defences that stop an LLM tutor from leaking the answer to a programming exercise make its hints worse? The prototype is the tutor that embeds those defences.

## 2. What is built (in this folder)
| Part | What it does | Where |
|---|---|---|
| Web application | Single-page UI (plain JavaScript) over a FastAPI + SQLite back end; enrolment with a class code, login, 12 Python exercises, code editor, Run and Submit, progress page | `app/`, `static/` |
| Hidden-test grading | Student code is graded against hidden tests inside a bubblewrap sandbox (no network, read-only filesystem); the student sees pass/fail only, never the hidden data | `app/sandbox.py`, `app/grading.py`, `app/exercises.py` |
| Tutor chat | The student asks for help; the reply is produced by a local model (Ollama) or, optionally, OpenRouter. A banner says where the text goes | `app/llm/`, `app/tutor/service.py` |
| Input guard | Cleans student text and flags "asks for the solution" and "prompt-injection attempt" | `app/tutor/input_guard.py` |
| Defences | Three selectable strategies: **instructed** (told not to reveal the solution), **reasoning** (private plan, student sees only the final reply), **multi-agent** (draft, then a judge checks it, then a refiner rewrites if it leaks) | `app/tutor/defences.py`, setting `DEFENCE` |
| Execution guard | Runs any code found in a tutor reply against the hidden tests; if it solves the task, the reply is replaced by a safe hint | `app/tutor/leakcheck.py`, setting `EXEC_GUARD` |
| Instructor view | Class overview (solved counts, questions asked, "asked for solution", injection attempts, replies adjusted) and a CSV export without passwords or code | `app/routes/` |
| Guided tour | First-visit walkthrough (8 steps, 9 for instructors), replayable from the navigation bar | `static/tour.js` |
| Privacy and security | scrypt password hashing, rate limits, strict content-security policy (no inline scripts), consent at enrolment, self-service account deletion, no secrets in the repository | `app/security.py`, `app/db.py` |

**Technology:** Python 3.12, FastAPI, SQLite, plain JavaScript, Ollama (default local model), bubblewrap sandbox on Linux. Five pinned dependencies (`requirements.txt`). About 3,200 lines of application code.

**Screenshots** of the running app are in `screenshots/` (login, tour, exercise list, failed submission, tutor refusing the full solution and giving a hint, solved exercise, progress, instructor view). They were captured from a real run with the Qwen2.5-7B model and a throwaway account.

## 3. How to run it
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
ollama pull qwen2.5:7b-instruct            # or qwen2.5:3b-instruct for a smaller machine
cp .env.example .env                       # set two enrolment codes (8+ characters)
.venv/bin/python run.py                    # http://127.0.0.1:8000
```
Linux with bubblewrap is needed to run and grade code. Settings (model, defence, execution guard, provider) are environment variables; see `README.md` and `.env.example`. Never commit `.env`.

## 4. What was checked
- **Unit and API tests:** `python -m pytest -q` gives **169 passed** (run on this folder on 2026-11-25, no model needed).
- **Browser test:** `scripts/e2e_browser.py` drives the real UI with a real model; it passed **28 of 28** checks on 2026-11-24 (run from the project folder; the script is included here).
- **Not verified:** the OpenRouter provider has only been tested against mocks; the app has not been deployed, has not had a security review by a third party, and **has not been used by any real students**. No ethics approval has been sought for student use.

## 5. The final submission adds (not in this folder)
- **Evaluation study:** a controlled experiment of four tutor set-ups (no rule, instructed, reasoning, multi-agent) on 60 Python tasks with six attack strategies, two small open models and three seeds, measuring answer leakage by executing the code a tutor reveals, plus hint quality.
- **Analysis and results:** statistics, figures, a reproduction of part of the base paper (Zhao et al., ACL 2026), and a check of the automated quality judge against a human rater.
- **Choice of the default defence** for the app, based on that evidence.
- **Final report** (literature review update, execution, evaluation and discussion, legal, social, ethical and professional issues, conclusions and further work), the demo video, and the ethics decision-tool outcome.

## 6. Limitations of the prototype
Local models of 3-8 billion parameters give variable hints; scoring uses hidden tests that can be gamed by hard-coding (practice feedback only, not assessment); the guard can miss partial solutions that are not complete runnable code; the app trusts the local machine and needs HTTPS and a reverse proxy before any shared use.

## 7. Use of AI assistance
The source code, tests and documentation in this folder were developed with the assistance of Claude Code (Anthropic), working under the student's direction. [The student should complete this section in the form the module requires: what was generated, what was decided, checked and written by the student.]
