# CLAUDE.md — Hons_Proj

Honours Project: do defences that stop an LLM Python tutor leaking answers make its hints worse? Two code bases: `Tutor_App/` (the guarded tutor web app, the
deliverable) and `Study/` (the experiment harness). **Start with `claude/README.md`** (overview, status, architecture, decisions, results, plan, runbook,
known issues, security rules). The current state and who does the next step is in `claude/01_status.md`; update it when you finish something.

## Rules (in addition to the user's global instructions)
- Evidence: never claim done/fixed/passing without running the check and seeing the output; say what was not verified.
- Never commit/push, delete, overwrite or migrate data without explicit approval for that action. Never read, print or commit `.env`, `data/secret.key`, `*.db`, API keys.
- Do not change experiment settings (tasks, prompts, turns, seeds, config names, analysis) without the owner's approval: results from different settings cannot be merged.
- Model-written code only runs inside the bubblewrap sandbox (Linux). On macOS use `--no-exec` generation only.
- Never use `pkill -f` / `pgrep -f` patterns that can match your own command line; use exact PIDs.
- Keep answers short; fix root causes; smallest change; add a regression test per bug fixed; get one independent review of non-trivial diffs.

## Commands
- App tests: `cd Tutor_App && .venv/bin/python -m pytest -q` (169). Run app: `.venv/bin/python run.py` (needs `.env`, see `Tutor_App/README.md`). Browser E2E: `Tutor_App/scripts/e2e_browser.py` (28 checks).
- Study tests: `cd Study && python -m pytest -q tests` (25). Progress of generation: `python Study/status.py`.
- Mac generation: `claude/06_mac_runbook.md`. Analysis chain on Linux: `claude/05_plan.md` (P7).
