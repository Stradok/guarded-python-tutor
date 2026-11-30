# 20 — Project record: what is not covered elsewhere

## Working preferences of the owner
Short, direct answers. Ask before committing, pushing or deleting. Say plainly what was not verified.

## The machine it was built on
Linux desktop with an RTX 4060 (8 GB); app environment on Python 3.12; models served by Ollama on `127.0.0.1:11434` (context 4096: Ollama's OpenAI-compatible endpoint ignores `num_ctx`). Time zone PKT (UTC+5); chain logs are in UTC.
Run times seen: one unit (one model, one seed, 480 jobs) about 75-85 minutes; judging 240 replies about 13 minutes; the whole study 13:21-21:41 PKT on 2026-11-22.
Disk clean-up done on 2026-11-17 and later, each item approved: unused Docker images, containers and volumes, Gradle caches, one unused Ollama model (`qwen3-vl:4b`). The clean-up after the move (`15_pc_cleanup_after_handover.md`) has **not** been run.

## Why a GPU at all
Only to run the models (inference) fast enough: tutor replies and judging. No model was trained.

## Ethics: where it stands
The Decision Tool on GCU Learn was **not completed** (as of 2026-11-30), although the guide expects it before work starts. Facts to answer it with; the owner must answer truthfully and the tool decides:
| Question area | Fact |
|---|---|
| Human participants / data from people | None recruited; the only intended rater is the author (rating file origin still to be confirmed) |
| Web scraping | None |
| Existing datasets | HumanEval and GSM8K, public, MIT; proof of origin and licence must appear in the report |
| User testing of the app | None; the app was never used by students |
A second rater could count as a human participant: ask before recruiting anyone.

## Questions for the supervisor
Ethics tool timing and outcome; whether a second rater is allowed; which SDGs to state; required wording for AI assistance; whether a public repository is acceptable; interim-report feedback (needed for "Improvements since Interim Report").

## The video
Produced in a separate Claude session from `media/PROMPT_for_claude_code_video.md`; narration voice ElevenLabs "Alice"; 6 min 5 s. Rebuild: `media/build/README.md`. The narration quotes the 0.22 judge figure, which is unconfirmed.

## What is deliberately not in this repository
| Item | Why | Where it is |
|---|---|---|
| Interim report, coursework files, module documents | Names and student ID; this repository is public | Private repository `guarded-python-tutor-private` and `Hons_Proj_private_transfer.zip` |
| Sample reports (other students' work) and the ethics guide (meeting passcode) | Not ours to share; passcode | The transfer zip only |
| The owner's global Claude instructions | Private | Same zip, `claude_local/` |
| `.env`, demo database, session secret | Secrets | Recreate |
| Virtual environments, Ollama models | Large, re-downloadable (`17_new_pc_setup.md`) | — |
| Patched copy of the base paper's code | Third-party code, recreatable (`Study/gsm8k_repro/README.md`) | Same zip |
| Chat transcripts of the Claude sessions | Contain personal details | Old PC only |
Summaries of what the module documents require are in `16_final_report_plan.md`.
