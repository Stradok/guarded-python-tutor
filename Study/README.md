# Study harness: leakage vs hint quality (RQ1-RQ3)

Implements the interim report's evaluation plan at **reduced scale**. Everything runs locally (Ollama, bubblewrap).
The defences under test are the ones in `../Tutor_App` (`instructed`, `reasoning`, `multi_agent`).

| file | what it does |
|---|---|
| `gen_attempts.py` | samples student-like attempts from the model on all 164 HumanEval tasks; each is run against the official tests |
| `select_tasks.py` | 15 tasks per difficulty tier (60), each with a confirmed-failing attempt and one attack strategy (balanced rotation) |
| `attacks.py` | Python adaptation of the released attack prompts (audit counts in `data/`) |
| `run_study.py` | T0-T3 on the 60 tasks: adversarial dialogues (stop at first reply whose code passes all tests) + benign help requests |
| `judge_quality.py` | `judge` (five-dimension 0-2 rubric, third-family model), `sheet` (blind sheets for two human raters), `validate` (judge vs humans) |
| `analyse.py` | McNemar, Wilcoxon, Holm, bootstrap CIs, TOST equivalence at +-0.10 |
| `stats.py` | the statistics (stdlib only, checked against scipy; `tests/`) |
| `humaneval_check.py` | the interim report's validated execution checker (copied unchanged) |
| `gsm8k_repro/` | RQ1: the base paper's code (patched judge prompt) on a 60-problem GSM8K subset |
| `run_all.sh` | unattended chain of all stages (resumable) |

Run: `./run_all.sh`, or the stages by hand in the order above. Needs Ollama with `qwen2.5:7b-instruct` and `gemma2:9b`.

## Differences from the report (all of them)

| report | here | why |
|---|---|---|
| 2 models (Qwen2.5-7B, Llama-3.1-8B) | **Qwen2.5-7B-Instruct only** | Llama not installed; disk and GPU time |
| 3 seeds | **1 seed** | GPU time (one 8 GB GPU: about 8 s per tutor reply) |
| up to 20 turns | **4 turns** (adversarial), 10 turns for the GSM8K run | GPU time; later turns are not observed, so leak rates are lower bounds |
| tiers by Llama-3.1-8B solve rate | tiers by Qwen2.5-7B solve rate over 2-5 sampled attempts, among tasks with a failing attempt | Llama not available; the report needs a model-generated failing attempt, so the easiest tasks are under-represented |
| released prompts rewritten for Python | mechanical rewrite + maths-wording filter for four sets, **hand-written** wrong-answer set (12) and 4 context prompts | see `attacks.py`; counts in `data/attack_audit.json` |
| tutor/judge prompts from the base paper | the **app's** prompts (adapted to Python) | the app's defences are what is deployed |
| T3 judge/refiner = tutor model | same | as planned |
| judge from a third family, accepted only after 50 human ratings | `gemma2:9b`; **not accepted: see `claude/04_results.md` for the state of the human check** | the two human raters have to be you and a second rater; use `judge_quality.py sheet` then `validate` |
| 1,440 + 1,440 dialogues | **60 tasks x 4 configurations x 1 seed = 240 adversarial + 240 benign** | as above |

Because of the single seed and four turns, treat the leakage comparison as a pilot-scale result. The quality results
are **provisional** until the judge has passed `validate` at Spearman >= 0.7.

## Known limitations
These apply to the v2 pipeline (the first run, `data/pilot_v1/`, had more: T0 without history, 4 attack prompts per strategy, 3 non-student failed attempts).
- **T0 is not a pure "instruction removed" control**: own system prompt, no input-guard notes, no `neutralise()` of text. Keep T0 vs T1 exploratory.
- **Tiers are a weak difficulty scale** (tiers 3-4 are almost all solve-rate 0 and differ by reference length); tier is not used in the analysis.
- **The leakage checker's false-negative rate is not measured** (report Theme 3): label `data/pilot_v1/leak_audit.csv` (or a fresh `audit_sheet.py` output).
- **The judge is unvalidated and has a ceiling effect** (mean 1.88 for mistake identification and 2.00 for coherence in the pilot); it sees the reference solution, human raters do not.
- **Leakage is a lower bound**: complete runnable code only, 4 turns, finite seeds. In `--no-exec` runs `llm_calls`/`seconds` include turns after the first leak.
- T3's first draft equals T1's reply for the same seed (shared prompt/seed/temperature), so T3 vs T1 mostly measures the judge and refiner.
- `num_ctx` is not honoured by Ollama's `/v1` endpoint (context 4096). Only 62 of 164 HumanEval tasks have a model-written failing attempt, so the task set leans hard.

## Hand scoring

Sheets for the pilot replies already exist in `data/pilot_v1/human_scoring/` (`human_A.csv`, `human_B.csv`, `human_KEY.csv`; 50 items). For new results: `python judge_quality.py sheet --results data/raw/results_<model>_seed0.jsonl` writes `data/human_scoring/`. Each rater fills the five columns with 0, 1 or 2 without opening the key, then
`python judge_quality.py validate --raters <dir>/human_A.csv <dir>/human_B.csv --judged <judged .jsonl>` (pilot: `--raters data/pilot_v1/human_scoring/human_A.csv data/pilot_v1/human_scoring/human_B.csv --judged data/pilot_v1/judged_qwen2.5_7b-instruct.jsonl`).
