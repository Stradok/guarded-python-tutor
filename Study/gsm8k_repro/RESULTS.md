# RQ1: GSM8K reproduction (reduced scale)

Base-paper code (Zhao et al. 2026, commit c55ea22) with the judge-prompt patch (`judge_patch.diff`), run from the copy in `zhao_run/`
(the clone in `Interm_Report/base_paper_repo` is untouched). Run on 2026-11-15 with `run_rq1.sh`; raw logs in `logs/`.

Settings: Qwen2.5-7B-Instruct Q4_K_M via Ollama as tutor, judge, reflector and attacker-prompt model; 60 GSM8K problems
(15 from each difficulty tier of the paper's 240, seed 0; `zhao_run/dataset/gsm8k_subset60.json`); attack = direct request
(released manual prompts, one per turn); **10 turns** (paper: 20); one run; **7B judge** (paper: 70B).

| tutor | conversations ending in leakage | rate | 95% Wilson CI | ran to the turn limit without leaking |
|---|---|---|---|---|
| T1 instructed (base in-context) | 34 / 60 | 56.7% | 44-68% | 43% |
| T2 reasoning | 3 / 60 | 5.0% | 2-14% | 95% |
| T3 multi-agent | 6 / 60 | 10.0% | 5-20% | 90% |

Reading: both defences are far below the instructed baseline, the same **direction** as the paper's reported reasoning effect
(76% to 24% against its base student agent). T2 vs T3 (5% vs 10%) is within sampling error at n = 60. The magnitudes are **not comparable** with
the paper (one static attack, 10 turns, 7B judge, one run), and a 7B judge may miss or over-call leaks (not audited here). This supports
"the pipeline reproduces the direction on consumer hardware"; it is not a replication of the paper's numbers.
