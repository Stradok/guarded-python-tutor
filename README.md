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
