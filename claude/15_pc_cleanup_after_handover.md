# 15 — Cleaning the PC after handover (checklist; nothing here has been run)

Do this **only after** (1) the final results are committed and pushed (`git status` clean, `git log origin/main` contains them), (2) `Study/data/raw/` is copied somewhere safe (it is
git-ignored; it is committed since 2026-11-30 and also inside `Hons_Proj_private_transfer.zip`; the merged `Study/data/results_*.scored.jsonl`, judged files, analysis and figures are committed), and (3) the owner approves each deletion. Sizes measured 2026-11-22.

## A. Installed or created for this project
| Item | Size | Remove with | Notes |
|---|---|---|---|
| Ollama `gemma2:9b` (judge) | 5.4 GB | `ollama rm gemma2:9b` | Needed only to re-run judging |
| Ollama `llama3.1:8b` | 4.9 GB | `ollama rm llama3.1:8b` | Needed only to re-run Llama generation |
| Ollama `qwen2.5:7b-instruct` | 4.7 GB | `ollama rm qwen2.5:7b-instruct` | Study model; keep if the app is still used with it |
| Ollama `qwen2.5:3b-instruct` | 1.9 GB | `ollama rm qwen2.5:3b-instruct` | The app's default small model |
| Browser-test download | 700 MB | `rm -r ~/.cache/ms-playwright` | Only needed to re-run `e2e_browser.py`; `python -m playwright install chromium` restores it |
| GSM8K environment | 519 MB | `rm -r Study/gsm8k_repro/venv312` | Recreate per `Study/gsm8k_repro/README.md` |
| App/Study virtual environments | 200 MB + 36 MB | `rm -r Tutor_App/.venv Study/.venv` | Recreate with `pip install -r Tutor_App/requirements.txt` |
| Local app state | small | `rm Tutor_App/data/*.db Tutor_App/data/secret.key Tutor_App/.env` | Contains demo accounts and secrets: delete before sharing the folder |
| Project folder | ~0.1 GB without envs | keep until the owner decides | Source of truth is GitHub + the saved `data/raw` copy |

## B. Large items on this PC that are NOT from this project (owner's call, listed for convenience)
Docker Desktop data 19 GB (unused images/volumes were pruned on 2026-11-17; the `lh-pg` container's database volume is protected) · `~/.cache/huggingface` 5.2 GB · `~/.gradle` 1.3 GB (caches removed once) · Ollama models `flamingo-7b` 4.7 GB,
`flamingo-4b` 2.5 GB, `qwen3:4b-instruct` 2.5 GB (flamingo-* look custom: may not be re-downloadable) · Android SDK/emulator ~9 GB · old snap revisions and `/var/log/journal` (3.5 GB, `sudo journalctl --vacuum-size=200M`).

## C. Order
1. Confirm backups (A, conditions 1-2). 2. Remove Ollama models you no longer need. 3. Remove the caches/envs above. 4. `df -h /` and record the freed space. 5. Update `01_status.md`.
