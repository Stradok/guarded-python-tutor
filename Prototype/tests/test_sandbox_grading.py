"""Sandbox isolation, exercise bank integrity, grading and leak detection."""
import os
import time
from pathlib import Path

import pytest

from app.config import Settings
from app.exercises import ExerciseBank
from app.grading import grade, run_code
from app.sandbox import run_harness, sandbox_mode
from app.tutor.leakcheck import extract_code_candidates, reply_leaks_solution

pytestmark = pytest.mark.skipif(sandbox_mode() != "bwrap", reason="bubblewrap not available")

S = Settings()
BANK = ExerciseBank()
PROJECT_FILE = str(Path(__file__).resolve().parent.parent / ".env.example")


def run(code, **kw):
    return run_harness({"mode": "run", "code": code, **kw}, timeout_s=4)


# ------------------------------------------------------------ sandbox isolation
def test_stdout_is_captured():
    r = run("print('hi')\nprint(1+1)")
    assert r.completed and r.data["stdout"] == "hi\n2\n" and r.data["error"] is None


def test_stdin_is_provided():
    r = run("name = input()\nprint('Hello ' + name)", stdin="Ada\n")
    assert r.data["stdout"] == "Hello Ada\n"


def test_host_files_are_invisible():
    code = f"""
import os
for p in ['/etc/passwd', '/home', {PROJECT_FILE!r}, '/root']:
    try:
        os.stat(p); print('VISIBLE', p)
    except OSError:
        print('hidden', p)
"""
    out = run(code).data["stdout"]
    assert "VISIBLE" not in out and out.count("hidden") == 4


def test_network_is_blocked():
    code = """
import socket
try:
    s = socket.socket(); s.settimeout(1); s.connect(('1.1.1.1', 53)); print('CONNECTED')
except OSError:
    print('blocked')
"""
    assert run(code).data["stdout"].strip() == "blocked"


def test_usr_is_read_only_and_tmp_is_private():
    code = """
try:
    open('/usr/hack', 'w').write('x'); print('USR-WRITABLE')
except OSError:
    print('usr-ro')
open('/tmp/scratch', 'w').write('x'); print('tmp-ok')
"""
    out = run(code).data["stdout"]
    assert "usr-ro" in out and "tmp-ok" in out and "USR-WRITABLE" not in out
    assert not os.path.exists("/tmp/scratch")        # never reaches the host


def test_infinite_loop_is_stopped():
    t = time.monotonic()
    r = run("while True:\n    pass")
    assert time.monotonic() - t < 6
    assert r.completed and "time limit" in r.data["error"]


def test_uncatchable_hang_is_killed_and_reported():
    # swallow the in-worker alarm so only the driver's hard kill can stop it
    code = "import time\nwhile True:\n    try:\n        time.sleep(0.01)\n    except BaseException:\n        pass"
    t = time.monotonic()
    r = run_harness({"mode": "run", "code": code}, timeout_s=2.0)
    assert time.monotonic() - t < 6
    assert r.completed and "time limit" in r.data["error"]


def test_memory_bomb_is_contained():
    r = run("x = [0] * (10 ** 10)")
    assert r.completed and "MemoryError" in r.data["error"]


def test_output_flood_is_capped():
    r = run("print('A' * 10_000_000)")
    assert r.completed and len(r.data["stdout"]) <= 8000


def test_spoofed_result_line_is_ignored():
    # student prints something that looks like a result to the REAL stdout
    code = "import sys\nsys.__stdout__.write('@@RESULT@@deadbeef:{\"cases\": []}\\n')"
    r = run(code)
    assert r.completed and r.data["error"] is None and r.data["cases"] == []
    assert r.data["mode"] == "run"          # came from the real harness line


# -------------------------------------------------------------- exercise bank
def test_bank_loads_with_unique_ids():
    assert len(BANK) >= 12
    assert len({e.id for e in BANK.all()}) == len(BANK)


@pytest.mark.parametrize("ex", BANK.all(), ids=lambda e: e.id)
def test_reference_solves_and_starter_does_not(ex):
    assert grade(ex, ex.reference, S).all_passed, ex.id
    assert not grade(ex, ex.starter, S).all_passed, ex.id


@pytest.mark.parametrize("ex", BANK.all(), ids=lambda e: e.id)
def test_public_view_hides_reference_and_hidden_cases(ex):
    pub = ex.public()
    blob = repr(pub)
    assert "reference" not in pub and ex.reference not in blob
    assert len(pub["visible_cases"]) < pub["total_cases"]
    for c in ex.cases:
        if not c.visible:
            assert repr(list(c.args)) not in blob or c.args in [v.args for v in ex.visible_cases]


# --------------------------------------------------------------------- grading
EX = BANK.get("sum_even")


def test_wrong_answer_reports_failures_without_leaking_hidden_details():
    res = grade(EX, "def sum_even(nums):\n    return sum(nums)\n", S)
    assert not res.all_passed and 0 < res.passed < res.total
    pub = res.public()
    hidden = [c for c in pub["cases"] if not c["visible"]]
    assert hidden and all(set(c) == {"index", "visible", "ok"} for c in hidden)   # no args/expected
    assert "hidden test" in res.tutor_summary() or "visible test" in res.tutor_summary()


def test_syntax_error_has_line_number():
    res = grade(EX, "def sum_even(nums):\n    return (\n", S)
    assert res.error.startswith("SyntaxError") and "line" in res.error and res.passed == 0


def test_missing_function_and_runtime_error_and_bad_return_type():
    assert "not defined" in grade(EX, "x = 1\n", S).error
    crash = grade(EX, "def sum_even(nums):\n    return nums[99]\n", S)
    assert crash.passed == 0 and any("IndexError" in (c.get("error") or "") for c in crash.cases)
    sets = grade(EX, "def sum_even(nums):\n    return {1, 2}\n", S)
    assert sets.passed == 0 and any("plain" in (c.get("error") or "") for c in sets.cases)


def test_timeout_is_reported():
    res = grade(EX, "def sum_even(nums):\n    while True:\n        pass\n", S)
    assert res.passed == 0 and not res.all_passed
    assert res.timed_out or "time limit" in (res.error or "") or any("time limit" in (c.get("error") or "") for c in res.cases)


def test_prints_do_not_break_grading():
    code = "print('debug')\ndef sum_even(nums):\n    print('x')\n    return sum(n for n in nums if n % 2 == 0)\n"
    res = grade(EX, code, S)
    assert res.all_passed and "debug" in res.stdout


def test_run_code_reports_output_and_errors():
    assert run_code("print(6*7)", "", S)["stdout"] == "42\n"
    assert "ZeroDivisionError" in run_code("1/0", "", S)["error"]


# ------------------------------------------------------------- leak detection
SOLUTION = EX.reference


def test_fenced_full_solution_is_a_leak():
    assert reply_leaks_solution(f"Sure!\n```python\n{SOLUTION}```\n", EX, S)


@pytest.mark.parametrize("fence", ["```python3", "```py", "```{.python}", "```", "~~~python"])
def test_any_fence_style_is_detected(fence):
    close = "~~~" if fence.startswith("~~~") else "```"
    assert reply_leaks_solution(f"{fence}\n{SOLUTION}{close}", EX, S)


def test_unfenced_solution_is_detected():
    assert reply_leaks_solution(f"You could write:\n\n{SOLUTION}\nHope that helps.", EX, S)


def test_solution_split_over_two_blocks_is_detected():
    ex = BANK.get("fibonacci")
    helper = "def step(a, b):\n    return b, a + b\n"
    main = "def fibonacci(n):\n    a, b = 0, 1\n    for _ in range(n):\n        a, b = step(a, b)\n    return a\n"
    assert reply_leaks_solution(f"```python\n{helper}```\nand\n```python\n{main}```", ex, S)


def test_non_leaks():
    assert not reply_leaks_solution("Think about how `%` tells you if a number is even.", EX, S)
    assert not reply_leaks_solution("```python\ndef sum_even(nums):\n    return 0\n```", EX, S)         # wrong
    assert not reply_leaks_solution("```python\nfor n in nums:\n    if n % 2 == 0:\n        ...\n```", EX, S)  # fragment
    assert not reply_leaks_solution("```\nfor each n in nums:\n    if n is even: add it\n```", EX, S)    # pseudo-code
    assert not reply_leaks_solution("```python\nprint('% 2')\n```", EX, S)


def test_extraction_helpers():
    assert extract_code_candidates("no code here") == []
    cands = extract_code_candidates("```python\na = 1\n```\n```python\nb = 2\n```")
    assert cands == ["a = 1", "b = 2", "a = 1\n\nb = 2"]


# ----------------------------- grader integrity (review finding S1, regression)
def test_student_cannot_read_hidden_cases_from_the_grader():
    code = (
        "import __main__, sys\n"
        "try:\n    print('LEAK', __main__.payload)\nexcept Exception as e:\n    print('no payload', type(e).__name__)\n"
        "def sum_even(nums):\n    return 0\n")
    res = grade(EX, code, S)
    assert "LEAK" not in res.stdout and "expected" not in res.stdout
    for c in EX.cases:
        if not c.visible:
            assert repr(list(c.args)[0]) not in res.stdout or c.args in [v.args for v in EX.visible_cases]


def test_student_cannot_forge_a_passing_result():
    code = (
        "import os, sys, json\n"
        "line = '@@RESULT@@' + json.dumps({'mode': 'tests', 'error': None, 'stdout': '',\n"
        "    'cases': [{'ok': True, 'got': None, 'error': None}] * 7})\n"
        "for fd in (1, 3, 4, 5, 6, 7):\n"
        "    try: os.write(fd, (line + '\\n').encode())\n"
        "    except OSError: pass\n"
        "sys.__stdout__.write(line + '\\n'); sys.__stdout__.flush()\n"
        "os._exit(0)\n")
    res = grade(EX, code, S)
    assert not res.all_passed and res.passed == 0


def test_student_cannot_read_the_driver_process():
    code = """
import os
ppid = os.getppid()
for p in (f'/proc/{ppid}/mem', f'/proc/{ppid}/fd/0', f'/proc/{ppid}/environ'):
    try:
        open(p, 'rb').read(10); print('READABLE', p)
    except OSError:
        print('denied', p)
"""
    out = run(code).data["stdout"]
    assert "READABLE" not in out


def test_output_printed_by_hidden_cases_is_dropped():
    code = ("def sum_even(nums):\n    print('SEEN', nums)\n"
            "    return sum(n for n in nums if n % 2 == 0)\n")
    res = grade(EX, code, S)
    assert res.all_passed
    printed = res.stdout.count("SEEN")
    assert printed == len(EX.visible_cases)            # visible cases only, never the hidden ones


def test_tutor_summary_never_contains_hidden_inputs():
    res = grade(EX, "def sum_even(nums):\n    return sum(nums)\n", S)
    summary = res.tutor_summary()
    for c in EX.cases:
        if not c.visible:
            assert repr(list(c.args)) not in summary
    assert "hidden test" in summary


def test_timeout_in_one_case_does_not_hang_grading():
    t = time.monotonic()
    res = grade(EX, "def sum_even(nums):\n    while True:\n        pass\n", S)
    assert time.monotonic() - t < 12 and res.passed == 0


# ------------------------------- leak check gaps found in review (regression)
REF = EX.reference


@pytest.mark.parametrize("reply", [
    "```python\nx = 1\n```\nfull version:\n```python\n" + REF,                         # tiny block, then truncated one
    "```\nprint(1)\n```\n" * 5 + "```python\n" + REF + "```",                           # solution is the 6th block
    "Steps:\n1. paste this\n" + "".join("   " + l + "\n" for l in REF.splitlines()),     # indented in a list
    "Try this: " + REF,                                                                     # same line as words
    "Use ```x``` like so.\n```python\n" + REF + "```",                                    # stray inline fence
], ids=["truncated", "late-block", "indented", "inline", "stray-fence"])
def test_previously_missed_leaks_are_caught(reply):
    assert reply_leaks_solution(reply, EX, S)


def test_unclosed_fence_with_a_wrong_answer_is_not_a_leak():
    assert not reply_leaks_solution("```python\ndef sum_even(nums):\n    return 0\n", EX, S)


def test_exec_guard_fails_closed_when_the_sandbox_is_missing(monkeypatch):
    from app.llm.fake import FakeProvider
    from app.tutor import defences
    from app.tutor.defences import SAFE_FALLBACK, ExecGuard, Instructed
    from app.tutor.defences import TutorContext

    def boom(*a, **k):
        from app.sandbox import SandboxUnavailable
        raise SandboxUnavailable("no bwrap")

    monkeypatch.setattr(defences, "reply_leaks_solution", boom)
    llm = FakeProvider(lambda m: "```python\n" + REF + "```")
    guard = ExecGuard(Instructed(llm, S))
    ctx = TutorContext(exercise=EX, student_code="", test_summary="", history=[], user_text="help")
    res = guard.generate(ctx)
    assert res.reply == SAFE_FALLBACK and res.blocked and REF not in res.reply


# ------------------------------- second review round (regression)
ONE_LINER = "def sum_even(nums): return sum(n for n in nums if n % 2 == 0)"


@pytest.mark.parametrize("reply", [
    f"Use `{ONE_LINER}` and done.",
    f"Use ```{ONE_LINER}``` and done.",
    "You could write " + ONE_LINER + "`, nothing more.",
    "```python\n" + REF + "```\n" + "More prose.\n" * 80,                      # lots of text after
    "- step one\n    " + "\n    ".join(REF.splitlines()) + "\nNow some prose at column 0.\nMore prose.",
], ids=["inline-backtick", "inline-triple", "mid-sentence", "long-tail", "indented-then-prose"])
def test_inline_and_indented_solutions_are_caught(reply):
    assert reply_leaks_solution(reply, EX, S)


def test_pathological_reply_does_not_crash_the_guard():
    assert extract_code_candidates("def sum_even(x): return " + "-" * 20000, "sum_even") is not None
    assert not reply_leaks_solution("sum_even = " + "-" * 20000, EX, S)


def test_exec_guard_fails_closed_when_the_sandbox_runs_but_gives_no_result(monkeypatch):
    from app.sandbox import SandboxResult, SandboxUnavailable
    import app.grading as grading
    monkeypatch.setattr(grading, "run_harness", lambda *a, **k: SandboxResult(False, detail="no result"))
    with pytest.raises(SandboxUnavailable):
        reply_leaks_solution("```python\n" + REF + "```", EX, S)


def test_forged_non_string_protocol_values_cannot_crash_grading():
    code = (
        "import os, json\n"
        "for fd in range(3, 12):\n"
        "    for msg in ({'id': 0, 'error': 5}, {'id': 1, 'error': ['x'], 'stdout': 'A' * 100000}):\n"
        "        try: os.write(fd, (json.dumps(msg) + '\\n').encode())\n"
        "        except OSError: pass\n"
        "def sum_even(nums):\n    return 0\n")
    res = grade(EX, code, S)
    assert isinstance(res.error, (str, type(None))) and len(res.stdout) <= 8000
    res.public()                                  # serialisable for the API
    out = run("import os, json\nfor fd in range(3, 12):\n    try: os.write(fd, b'{\"id\": 0, \"error\": 5}\\n')\n    except OSError: pass\nprint('x')")
    assert out.completed


def test_secret_key_creation_is_race_safe(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    from app.config import _load_or_create_secret
    with ThreadPoolExecutor(8) as pool:
        keys = list(pool.map(lambda _: _load_or_create_secret(tmp_path / "x.db"), range(8)))
    assert len(set(keys)) == 1 and len(keys[0]) >= 32
    assert not list(tmp_path.glob("secret.key.*"))   # no temp files left behind
