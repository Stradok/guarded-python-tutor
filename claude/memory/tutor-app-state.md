---
name: tutor-app-state
description: "Honours Project (guarded Python tutor + leakage study): where it lives, where the current knowledge is, and the traps"
metadata:
  node_type: memory
  type: project
  originSessionId: 46580fe2-9b90-4a5b-af64-174e6470d964
  modified: 2026-11-30T15:31:56.063Z
---

The repo is `Hons_Proj/Hons_Proj/` (GitHub `Stradok/guarded-python-tutor`, public). **Current knowledge lives in the repo, not here:** start with the prompt at the top of `README.md`, then `claude/01_status.md`. Check those before relying on anything remembered.

State on 2026-11-30: app and full study (2 models x 3 seeds) built and run; 169 app tests, 37 study tests. Open: origin of the human rating file is unconfirmed (do not quote the 0.22), ethics Decision Tool not completed, leak audit, default defence, final report (student writes it).

**Why:** the user is moving to another computer and wants any new session to continue from the repo.
**How to apply:** never kill by pattern (`pkill -f` / `pgrep -f` matched the shell wrapper twice; use exact PIDs). Never commit `.env`, keys, databases, private coursework or names/IDs. Commit or push only on explicit approval. The user wants short, direct answers.
