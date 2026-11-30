## Start here: prompt for a new Claude session
Paste this into Claude Code, opened in this folder:

```text
You are taking over this project. Before changing anything:
1. Read PROJECT_BRIEF.md (the whole project in one file), then CLAUDE.md (rules and commands) and claude/README.md (index).
2. Read in this order: claude/01_status.md (state and next steps), 00_overview.md, 02_architecture.md, 04_results.md,
   07_known_issues.md, 08_security_privacy.md. Then whatever the task needs: 10_history, 11_how_to_run, 16 (report plan),
   17 (new computer), 18 (what every file is), 19 (the prototype), 20 (project record).
3. What is what: Tutor_App/ = the web app. Study/ = the experiment, with committed data (data/), raw per-run files (data/raw/),
   cleaned logs (run_logs/) and discarded ratings (data/discarded_ratings/, NOT evidence). Prototype/ and Prototype.zip = app-only
   snapshot submitted as the prototype. media/ = video material and the finished video. claude/ = knowledge base.
4. Do not get these wrong (check them in claude/04_results.md and 01_status.md; they may have changed):
   - Leakage results are the solid finding. Qwen2.5-7B: no rule 49%, instructed 34%, reasoning 4%, multi-agent 19%.
     Llama-3.1-8B: no rule 62%, instructed 1%, reasoning 0%, multi-agent 0%.
   - The automated judge is NOT validated. The origin of the human rating file is unconfirmed: do not quote the 0.22 or the
     hand-rated sample until the owner confirms it.
   - The final report is not written, and it is the student's to write. The ethics Decision Tool was not completed.
   - No real students have used the app. No model was trained.
5. Rules: ask before committing, pushing, deleting or overwriting. The repository is PUBLIC: never add .env, keys, databases,
   coursework documents, names, emails or student IDs. Never claim something passes without running it
   (Tutor_App tests: 169; Study tests: 37). Do not change experiment settings. Model-written code runs only in the sandbox.
   Keep answers short and direct.
6. On a new computer follow claude/17_new_pc_setup.md. Coursework documents are only in the private companion repository
   (Stradok/guarded-python-tutor-private, invitation only; folder private/) and in Hons_Proj_private_transfer.zip.
Finish by telling me the current state in a few lines and asking what to do next.
```

---

# Guarded Python Tutor

An Honours Project on LLM programming tutors: **do defences that stop a tutor from leaking the answer make its hints worse?**
This repository holds the guarded tutor web app and the experiment harness that measures the trade-off.

| Folder | What |
|---|---|
| `Tutor_App/` | The deliverable: a classroom web app where students solve Python exercises and ask an LLM tutor for hints. The tutor is wrapped in an anti-leak defence (instructed / reasoning / multi-agent + an execution guard). Local models via Ollama by default; OpenRouter optional. First-visit guided tour. |
| `Study/` | The experiment harness: HumanEval tasks, four tutor configurations, execution-based leak scoring, a rubric judge, and the statistics from the project's analysis plan. `Study/mac/` has the scripts for running the model generation on a MacBook. |
| `claude/` | The project knowledge base: overview, status, architecture, decisions, results, plan, runbooks, known issues, security rules, history. **Start at `claude/README.md`.** |
| `media/` | Video material and the finished demo video (`media/output/project_demo.mp4`). |
| `Prototype/`, `Prototype.zip` | App-only snapshot for the prototype submission, with `PROTOTYPE_REPORT.md`. |
| `PROJECT_BRIEF.md` | The whole project in one self-contained file (proposal, changes, results, prototype, state), for any AI or reader. |
| `CLAUDE.md` | Rules and pointers for Claude Code sessions in this repo. |

Moving to another computer: `claude/17_new_pc_setup.md`. What every file is: `claude/18_file_inventory.md`.

## Quick start (app, Linux)
```bash
cd Tutor_App
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
ollama pull qwen2.5:3b-instruct
cp .env.example .env            # set two enrolment codes
.venv/bin/python run.py         # http://127.0.0.1:8000
```
More: `claude/11_how_to_run.md`. Status and next steps: `claude/01_status.md`.

Builds on Zhao, Knežević and Käser (ACL 2026, arXiv 2604.18660; `epfl-ml4ed/tutor-robustness-eval`, MIT). Real-student use needs ethics approval and a university-reviewed privacy notice.
