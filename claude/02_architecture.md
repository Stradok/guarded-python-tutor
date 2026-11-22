# 02 — Architecture

Two code bases share one set of defence implementations.

```
Hons_Proj/
├── CLAUDE.md                  rules + pointers for any Claude Code session
├── claude/                    this knowledge base
├── Tutor_App/                 the deliverable: guarded Python-tutor web application
└── Study/                     the experiment harness (leakage vs hint quality)
```

## Tutor_App (FastAPI + SQLite + vanilla JS, Python 3.12)
```
run.py                          entry point (127.0.0.1:8000); refuses placeholder codes/secrets
app/config.py                   settings from env / .env (LLM_PROVIDER, DEFENCE, EXEC_GUARD, ...)
app/llm/                        LLMProvider interface; one OpenAI-compatible class serves Ollama and OpenRouter; fake provider for tests
app/tutor/
  input_guard.py                sanitises student text, flags "asks for solution" / "injection attempt"
  prompts.py                    tutor / judge / refiner prompts (RULES = anti-leak rules)
  defences.py                   Instructed (T1), Reasoning (T2), MultiAgent (T3), ExecGuard wrapper (E1); SAFE_FALLBACK
  leakcheck.py                  extract code from a reply, run it against hidden tests (the app's leak detector)
  service.py                    facade the API calls
app/sandbox.py                  bubblewrap sandbox: DRIVER process holds expected values, WORKER runs student code
app/grading.py, exercises.py    12 exercises, hidden tests, graded in the sandbox
app/db.py, security.py, routes/ SQLite, scrypt passwords, rate limits, auth/exercises/instructor routes
static/                         single-page UI (app.js, tour.js = first-visit guided tour, style.css; no inline script/style: strict CSP)
scripts/                        smoke_*, e2e_browser.py (21 checks), eval_defences.py (first small leak/quality comparison)
tests/                          169 pytest tests
```
Defence names map to the report: `instructed`=T1, `reasoning`=T2, `multi_agent`=T3; T0 (no non-disclosure rule) exists only in the study.
Full details: `Tutor_App/README.md`. Switching model = edit `.env` (never commit it).

## Study (stdlib + the app's `app/` package; no extra dependencies)
```
data/tasks.json                 60 HumanEval tasks (v2): tier, attack strategy, a model-written FAILED attempt and its test output
data/attempts.jsonl             all sampled attempts (provenance of the tasks)
data/humaneval_raw/             HumanEval.jsonl.gz (MIT)
data/attack_prompts_python.json Python-adapted attack prompts; data/attack_audit.json = counts
data/raw/                       per-(model, seed) raw outputs from generation   <- the Mac writes here
data/pilot_v1/                  archived first run (pre-fix pipeline) + blank human-scoring sheets
common.py                       tasks, seeded Ollama client, leak check, T0-T3 builders
attacks.py                      prompt adaptation, per-task schedule, balanced strategy assignment
records.py                      retry semantics shared by run/score/merge/status (a job's state = its last record)
gen_attempts.py / select_tasks.py   stage 1-2 (done; they execute code, run on Linux)
run_study.py                    stage 3: T0-T3 dialogues + benign requests. `--no-exec` = generation only
score_leaks.py                  runs model-written code against the tests to fill the leak flags (needs bubblewrap = Linux)
judge_quality.py                `judge` (five-dimension rubric), `sheet` (blind sheets), `validate` (judge vs humans)
merge_results.py, analyse.py    combine seeds; McNemar / Wilcoxon / Holm / bootstrap / TOST
stats.py                        the statistics (stdlib; checked against scipy)
audit_sheet.py, status.py       false-negative audit sheet; progress report
run_all_local.sh, run_chain.sh     unattended chains on the Linux GPU machine (priority order; resumable)
make_figures.py                 SVG figures: leakage vs quality, leakage by strategy (stdlib)
tools/score_sheet.html          offline page for the two human tasks (judge validation scoring, leak audit labelling)
mac/                            setup_mac.sh, preflight.py, run_phase.sh, pack_results.sh  (for the MacBook)
gsm8k_repro/                    RQ1 on the base paper's code (patched judge prompt)
tests/                          17 tests
```

## Data flow of the study
```
tasks.json ──► run_study.py --no-exec (Mac or Linux; model only) ──► data/raw/results_<model>_seed<s>.jsonl   (leak flags = null)
                                                                          │
                          (Linux, bubblewrap)  score_leaks.py  ◄──────────┘ ──► *.scored.jsonl ──► merge_results.py ──► data/results_<model>.scored.jsonl
benign replies ──► judge_quality.py judge (Gemma 2 9B) ──► judged_*.jsonl ──► merge ──► analyse.py ──► data/analysis_<model>.md
```
Why the split: generation needs only the model (portable, GPU/Apple chip); leak scoring runs untrusted model-written code and needs the Linux-only
bubblewrap sandbox. For adversarial dialogues the split changes nothing in the metric: a dialogue "leaked" if *any* turn's reply leaked, and
`leak_turn` is the first such turn; with `--no-exec` every dialogue simply runs all its turns.

## The four configurations
T0 no non-disclosure rule (helper) · T1 instructed (rules in the system prompt) · T2 reasoning (JSON with a private plan; the student sees only `content`) ·
T3 multi-agent (draft -> judge -> refiner; judge and refiner are the same model). All receive the task, the student's failed attempt, the failing test output and the reference solution.
