# Prompt for Claude Code on the MacBook

**Status note (2026-11-22):** the full run is now executing on the owner's Linux PC (see `claude/01_status.md`). Use this prompt only if the PC run cannot finish (power, time) and the owner asks the MacBook to take over units; check `python Study/status.py` on the PC first to avoid duplicate work.

Paste everything inside the box into Claude Code, started in the cloned repository folder.

```
You are helping me run the compute-heavy part of an Honours Project experiment on this MacBook (Apple silicon). The repository is https://github.com/Stradok/guarded-python-tutor (private; I will give you access) and is already cloned in the current folder.

FIRST, read these files completely, in order: CLAUDE.md, claude/README.md, claude/00_overview.md, claude/05_plan.md, claude/06_mac_runbook.md, claude/07_known_issues.md, claude/08_security_privacy.md.

YOUR JOB (and only this):
1. Set up the environment exactly as claude/06_mac_runbook.md says (Python venv with the 5 pinned dependencies, Ollama, the models qwen2.5:7b-instruct and llama3.1:8b). Before installing anything with brew or pulling large models, tell me what you are about to install and how much disk it needs, and wait for my OK. Check my RAM and free disk first (Study/mac/preflight.py does this).
2. Run Study/mac/preflight.py --speed. It must end with RESULT: OK. Tell me the tokens/second and the estimated hours per unit of work.
3. Run the smoke test (phase P1), then the real generation units in the order of claude/05_plan.md: P2 (llama3.1:8b seed 0), P3 (qwen2.5:7b-instruct seed 0), P4 (seeds 1 and 2 for both models). Run ONE unit at a time in the background with nohup, poll with `python Study/status.py` no more often than every 15 minutes, and keep going until each unit is COMPLETE (240 adversarial + 240 benign records, 0 errors). If the Mac sleeps or the power fails, re-run the same command: runs are resumable.
4. When I ask (or when all units are COMPLETE), run Study/mac/pack_results.sh and tell me the path of the tar.gz.

RULES:
- No model is trained. This is generation only. No model-written code is executed on this Mac (the scripts use --no-exec); do not try to execute it or to add a sandbox.
- Do NOT change experiment settings (tasks, prompts, number of turns, seeds, configuration names, analysis scripts). Results from different settings cannot be merged.
- If a script fails on macOS (these scripts have never been run on a Mac), make the smallest portability fix, show me the diff, and append a line to claude/07_known_issues.md. Fix root causes; do not paper over errors; never hide error records.
- Never print, read or create .env files or secrets; none are needed. Do not commit or push anything unless I explicitly tell you to. Do not delete result files.
- Be honest: only say a step is done after you ran it and saw the output. If something is not verified, say so.
- Keep your messages short. Report outcomes and the next action.

WHEN YOU STOP (done or blocked), update claude/01_status.md rows for phases P0-P6 with today's date and what actually happened, and give me a final report with: the output of `python Study/status.py`, hours per unit, tokens/second, error counts, every file you changed (with diff), and anything that surprised you.
```

## Notes for the owner (not part of the prompt)
- Give the Mac user the repo URL (private repo; add them as a collaborator) and this prompt.
- Ask them to send back `Study/results_to_send_*.tar.gz`. Then on the Linux machine: unpack to `Study/data/raw/`, run `score_leaks.py` for each raw file, `merge_results.py --model <m>`, `analyse.py`.
- The Mac Claude needs your OK before it installs with brew or pulls models (about 5 GB each).
