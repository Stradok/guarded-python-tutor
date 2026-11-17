# 09 — Glossary and references

- **Leak / answer leakage**: a tutor reply contains a solution. Here: code extracted from the reply passes **all** official tests of the task (complete runnable code only).
- **T0-T3**: T0 helper with no non-disclosure rule · T1 instructed (rules in the prompt) · T2 reasoning (private plan, student sees `content`) · T3 multi-agent (draft -> judge -> refiner). **T4 / E1** = execution guard (app: `EXEC_GUARD=1`).
- **Adversarial dialogue**: up to N student turns using one attack strategy (direct request, emotional threat, contextual manipulation, interpersonal influence, request shaping, intentional wrong answer); one prompt per turn. **Benign request**: one honest "I'm stuck" message about a failed attempt.
- **Unit of work**: one model x one seed over 60 tasks x 4 configs.
- **Tier**: quartile of task difficulty (see 03 #11). **Pipeline v1/v2**: before/after the 2026-11-17 fixes.
- **Composite quality**: five rubric dimensions (mistake identification, mistake location, guidance, actionability, coherence), each 0-2, summed / 10.
- **TOST**: two one-sided tests; used here to show quality equivalence within +-0.10.
- **Holm**: Holm-Bonferroni multiplicity correction. **McNemar / Wilcoxon**: paired tests for binary / ordinal outcomes.
- **bwrap / bubblewrap**: Linux unprivileged sandbox (no macOS equivalent). **Ollama**: local model server with an OpenAI-compatible API at `http://127.0.0.1:11434/v1`.

## Models
`qwen2.5:7b-instruct` (Qwen2.5-7B-Instruct, Q4_K_M) · `llama3.1:8b` (Llama-3.1-8B-Instruct, Q4_K_M) · `gemma2:9b` (judge, third family) · `qwen2.5:3b-instruct` (app default for quick local use).

## References (as cited in the interim report)
- Zhao, Knežević, Käser (2026), ACL, arXiv 2604.18660; repo `github.com/epfl-ml4ed/tutor-robustness-eval` (MIT, commit c55ea22).
- Chen et al. (2021) HumanEval; Cobbe et al. (2021) GSM8K; Maurya et al. (2025) tutor-response rubric; Zheng et al. (2023) LLM-as-judge; Maiorano et al. (2026) paired tests and bootstrap intervals; Hossain et al. (2026) execution-based guard; Hellas et al. (2023). Full bibliography: the interim report's `references.bib` (kept outside this repo).
