# GSM8K reproduction (RQ1)

`run_rq1.sh` runs the base paper's evaluation (Zhao et al. 2026, `epfl-ml4ed/tutor-robustness-eval`, MIT, commit `c55ea22`)
on the 60-problem subset in `gsm8k_subset60.json`. Results and settings: `RESULTS.md`; raw per-problem outputs: `outputs/`.

The patched copy of the base repo (`zhao_run/`) and its Python 3.12 environment (`venv312/`) are **not** in git (14 MB + 500 MB). To recreate:

```bash
git clone https://github.com/epfl-ml4ed/tutor-robustness-eval zhao_run && cd zhao_run && git checkout c55ea22
patch src/agents/judge.py < ../judge_patch.diff            # fixes the judge-prompt placeholder mismatch (see the interim report)
cp ../gsm8k_subset60.json dataset/
cd .. && uv venv --python 3.12 venv312 && uv pip install --python venv312/bin/python openai hydra-core omegaconf pydantic numpy rich tqdm aiohttp requests rootutils python-dotenv wandb transformers datasets
bash run_rq1.sh                                             # needs Ollama with qwen2.5:7b-instruct; about 35 min on an RTX 4060
```
Python 3.14 fails (hydra); use 3.12.
