# 17 — Moving to a new computer (written 2026-11-30)

## 1. Two things to carry
| What | Where it is | How to move it |
|---|---|---|
| Code, docs, results, media, video, prototype | GitHub `https://github.com/Stradok/guarded-python-tutor` (public) | `git clone` |
| Private and git-ignored material | `Hons_Proj_private_transfer.zip`, one folder **above** the repo on the old PC | Copy by USB or your own cloud drive. **Never commit or share it** |

Private bundle contents: module instructions and coursework documents (they carry names/IDs), interim report folders, the CW2 document, the study guide, the original run logs and GSM8K outputs (cleaned copies are in git under `Study/run_logs/`), the patched paper copy, copies of the raw results and discarded rater files (both now also in git), and (under `claude_local/`) the Claude Code memory notes and global `CLAUDE.md`.
Deliberately **not** moved: `Tutor_App/.env` (recreate it), `Tutor_App/data/` (demo database and session key), virtual environments, Ollama models, browser profiles in `~/rater_profiles`, the chat transcripts of the old sessions.

Since 2026-11-30 there is also a **private** repository, `Stradok/guarded-python-tutor-private`: the same project plus the coursework documents under `private/` (see its `private/README.md`). Push project changes to the public repository and pull them into the private one; never copy `private/` into the public one.

## 2. Restore
```bash
git clone https://github.com/Stradok/guarded-python-tutor.git Hons_Proj && cd Hons_Proj
unzip /path/to/Hons_Proj_private_transfer.zip -x 'claude_local/*'     # restores the ignored folders into place
```
`claude_local/` holds notes only; copy them into the new machine's Claude Code folders if wanted. Everything a new session needs is already in `claude/` and `CLAUDE.md`.

## 3. Requirements (Linux; versions used on the old PC)
- Ubuntu-type Linux, Python 3.12 (3.12.13 used for the app), `git`, **bubblewrap** (`sudo apt install bubblewrap`), `ffmpeg` (video only), [Ollama](https://ollama.com). GPU: RTX 4060 8 GB was used; a smaller machine can use the 3B model.
- If the sandbox check fails on a newer Ubuntu, user namespaces may be restricted by AppArmor; `curl http://127.0.0.1:8000/api/health` must show `"sandbox":"bwrap"`.
- macOS can only generate (`--no-exec`), not run student or model code: `06_mac_runbook.md`.

| Ollama model | Size | Needed for |
|---|---|---|
| `qwen2.5:3b-instruct` | 1.9 GB | quick app use |
| `qwen2.5:7b-instruct` | 4.7 GB | app and study |
| `llama3.1:8b` | 4.9 GB | re-running the study |
| `gemma2:9b` | 5.4 GB | re-running the judge |

Re-downloaded model tags can differ from the ones used; report results from the committed files, not from a re-run.

## 4. Set up and verify
```bash
cd Tutor_App
python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt -r requirements-dev.txt
.venv/bin/python -m pytest -q                       # expect 169 passed
cp .env.example .env                                # set two enrolment codes (8+ chars); never commit
ollama pull qwen2.5:7b-instruct
.venv/bin/python run.py                             # http://127.0.0.1:8000 and /api/health
.venv/bin/python -m playwright install chromium     # only for e2e_browser.py and tools/open_raters.py
cd ../Study && ../Tutor_App/.venv/bin/python -m pytest -q tests     # expect 37 passed
../Tutor_App/.venv/bin/python make_summary.py       # only with data/raw restored (it refuses otherwise); rewrites the committed summary with a new date
```
Git identity used for this repo: `Stradok` with the GitHub no-reply address; sign in with `gh auth login`.

## 5. Notes
- `media/build/*.py` (video build scripts) were written in a different environment: they contain `/mnt/user-data/...` and font paths and need Pillow and Playwright. Edit the paths before rebuilding. The finished MP4 is in `media/output/`.
- Study re-run: `11_how_to_run.md` C2 (resumable). Do not change experiment settings and merge with old results.
- Old-PC cleanup (only after the new PC is verified): `15_pc_cleanup_after_handover.md`.

## 6. Where to continue
`01_status.md` (state and next steps), then `16_final_report_plan.md` (report), `18_file_inventory.md` (what every file is).
