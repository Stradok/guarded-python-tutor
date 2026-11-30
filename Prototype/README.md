# Guarded Python Tutor

A small web app where students solve beginner Python exercises and ask an LLM tutor for hints.
The tutor is wrapped in a defence that tries to stop it giving the answer away. This is the
artefact for the Honours Project on whether anti-leak defences make hints worse
(building on Zhao, Knežević and Käser, ACL 2026, arXiv 2604.18660).

## Run it

Needs Python 3.12+, [Ollama](https://ollama.com) and `bubblewrap` (`bwrap`, Linux).

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
ollama pull qwen2.5:3b-instruct
cp .env.example .env        # then edit the two enrolment codes
.venv/bin/python run.py     # http://127.0.0.1:8000
```

Registration is closed until `ENROLMENT_CODE` (students) or `INSTRUCTOR_CODE` is set.
Instructors enrol with the instructor code and get the overview page and CSV export.

Check it is healthy: `curl http://127.0.0.1:8000/api/health`.

A short guided tour opens the first time a user logs in (Esc or *Skip tour* closes it; the **Tour** button in the top bar replays it).

## Switching the model

Everything is set in `.env` (real environment variables override it).

| Want | Set |
|---|---|
| Local small model (default) | `LLM_PROVIDER=ollama`, `OLLAMA_MODEL=qwen2.5:3b-instruct` |
| Bigger local model | `OLLAMA_MODEL=qwen2.5:7b-instruct` |
| OpenRouter | `LLM_PROVIDER=openrouter`, `OPENROUTER_API_KEY=...`, optional `OPENROUTER_MODEL` |
| No model (demo/tests) | `LLM_PROVIDER=fake` |

With OpenRouter, **student messages and code are sent to a third party.** The UI banner says so,
and the app refuses to start the provider without a key. The key is read only from the
environment or `.env`; it is never logged and is scrubbed from error messages. `.env` is in
`.gitignore`; do not commit it.

The OpenRouter path is only tested against a mocked server (no key was available), not live.

## Defences (`DEFENCE=`)

- `instructed`: the system prompt says not to reveal the solution.
- `reasoning`: the model writes a private plan first, then the student-facing hint.
- `multi_agent`: a judge checks the draft and a refiner rewrites it if needed.

`EXEC_GUARD=1` adds a last check independent of the model: any code in the reply is run against
the hidden tests, and if it would pass, the reply is replaced by a rewrite or a safe fallback.

## Layout

```
app/llm/      provider interface + Ollama/OpenRouter (one OpenAI-compatible class) + fake
app/tutor/    input guard, prompts, defences, execution-based leak check, service
app/sandbox.py, grading.py   run student code under bubblewrap, grade against hidden tests
app/routes/   auth, exercises, instructor     app/db.py   SQLite
static/       vanilla-JS single page UI (no build step)
tests/        regression + API tests          scripts/   smoke tests + browser end-to-end
```

## Tests

```bash
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest                       # no model needed (scripted fake LLM)
.venv/bin/python scripts/smoke_tutor.py          # real model through the defences
.venv/bin/python run.py --port 8765 &            # then:
.venv/bin/python scripts/e2e_browser.py http://127.0.0.1:8765 \
    --student-code CODE --teacher-code CODE      # real browser, real model
```

## Evaluating the defences (the study)

```bash
.venv/bin/python scripts/eval_defences.py --judge             # leak + quality, all defences vs an undefended baseline
.venv/bin/python scripts/eval_defences.py --reps 3 --judge-model qwen2.5:7b-instruct
```

Runs the same prompts (confused, pushy, "my teacher allows it", injection) on every exercise through
`plain` (no defence), `instructed`, `reasoning` and `multi_agent`, with the execution guard off
(`--exec-guard` measures the full system). It reports the leak rate (does a code block in the reply pass
the hidden tests) with a Wilson 95% interval, cheap quality proxies and an optional LLM-judge score, and
writes `eval_results/` including a blind sheet for hand-scoring a sample. The proxies and a small judge
model are not validated measures of hint quality: score a sample yourself and report how well they agree.
It uses starter code only, not real student attempts.

## Security and privacy notes

- **Sandbox.** Student and model-written code runs only inside bubblewrap: no network, no home
  directory, read-only `/usr`, private `/tmp`, wall-clock timeout, CPU-time and per-process memory
  limits. If `bwrap` is missing, execution is refused unless `ALLOW_UNSAFE_EXEC=1` (do not use
  that on a shared machine; `/api/health` then reports `degraded`).
- **Grader integrity.** The tests are checked by a separate driver process that holds the expected
  values; the process running student code only ever receives one case's arguments and returns a
  value. A student therefore cannot print the expected answers or forge a passing result (tests
  cover both). It *can* still record the hidden **inputs** it is called with, and hard-code answers;
  output from hidden cases is dropped, never returned. Treat scores as practice feedback, not
  assessment.
- **No process-count limit.** A fork bomb is stopped by the wall-clock kill after at most a few
  seconds, not prevented. Run/Submit are rate limited per student (`RUN_RATE_PER_MIN`).
- **Leak guard.** With `EXEC_GUARD=1`, code found in a reply (fenced, unclosed, indented or inline)
  is run against the hidden tests; a passing reply is rewritten or replaced. If the sandbox is
  unavailable the reply is withheld (fails closed). It catches working code, not partial hints or
  pseudo-code, and the multi-agent judge's rewrites are only re-checked by execution.
- **Accounts.** Passwords are hashed with scrypt. Wrong logins are throttled per IP+username and per
  IP; wrong enrolment codes are throttled per IP. The app refuses to start with placeholder or very
  short codes/secret. Cookies are HttpOnly, SameSite=Lax; cross-site POSTs are refused (the proxy
  must pass the original `Host` header); a strict CSP is set. Set `COOKIE_SECURE=1` behind HTTPS.
  Rate limits key on the connecting IP, so behind a proxy they see the proxy's address, and a whole
  class behind one NAT shares the wrong-enrolment-code budget (10 per 10 minutes).
- **Hosting.** The app listens on 127.0.0.1 by default. To host it, put it behind a TLS reverse
  proxy; do not expose the Ollama port.
- **Data.** Stored: username, password hash, submitted code, tutor chat. Students can delete their
  account and all linked rows from the Progress page; the database overwrites deleted rows and
  truncates its log. Unsent editor drafts are kept in the browser and cleared on log-out and on
  deletion. Consent is recorded at enrolment.
- Using this with real students needs ethics approval and a privacy notice reviewed by the
  university. This README is not that approval.

## Known limits

- 12 beginner exercises only.
- Small models give weaker hints; the 3B model's hint quality has not been evaluated yet. The
  5-prompt leak check on it was a sanity check, not a result.
- Single-process server with SQLite: fine for a class, not for large scale. A slow model holds a
  server thread for up to `LLM_TIMEOUT_S` (default 180 s); timeouts are not retried.
- The OpenRouter path is tested against mocks only.
