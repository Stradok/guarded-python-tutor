# 14 — Ethics and privacy checklist

The interim report says no formal approval is expected because the **study** uses public benchmarks and model text, with no participants ("to be confirmed with the supervisor through the school's screening form").
Use this list for the screening form and for any later classroom use of the **app**.

## A. The study (as designed)
- Data: HumanEval and GSM8K (public), model-generated text. No participants, no personal data. Raters score model outputs only.
- Confirm with the supervisor that two human raters scoring model outputs (the student and one other) do not need approval. Record who the second rater is and that they consented to help.
- Model licences (Qwen2.5, Llama 3.1, Gemma 2) allow research use; check the licence texts and cite them.

## B. The app, if real students will ever use it (needs ethics approval first)
| Topic | State in the app | To do before use |
|---|---|---|
| Consent | Checkbox + privacy notice at enrolment, timestamp stored | University-reviewed notice and participant information sheet |
| Data stored | Username, scrypt hash, code, tutor chat, safety-check flags | Justify each item; no names/emails collected (keep it that way) |
| Retention and deletion | Self-service delete removes all linked rows and overwrites them | Fix a retention period; say who can see data (instructor) |
| Third parties | Local Ollama by default; OpenRouter only with a key, banner warns | Do not enable OpenRouter for students without approval and a data-processing statement |
| Security | HTTPS needed in production (`COOKIE_SECURE=1`), rate limits, strict CSP, sandboxed code | Reverse proxy with TLS; do not expose the Ollama port; run behind the university network if required |
| Assessment use | Scores are practice feedback only (sandbox can be gamed) | Do not use for marks |
| Vulnerable users / safeguarding | Tutor chat is free text | Add a "do not share personal information" prompt; decide how reports are handled |
| Evaluation with students | Not done | Separate protocol, approval, and a plan for analysing chat logs |

## C. Questions for the supervisor
1. Does the screening form treat the study as "no human participants"? 2. May the app be piloted with a class, and under which approval route? 3. Who may be the second rater? 4. Are public GitHub repositories acceptable for coursework code (the repo is currently public)? 5. Is a statement about GenAI use required, and in what form?
