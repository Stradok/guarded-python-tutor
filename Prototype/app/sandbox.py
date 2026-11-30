"""Run untrusted Python (student code, code written by a language model) safely.

Isolation (bubblewrap): fresh namespaces for network, PID, IPC and user; a
private tmpfs for /tmp; the host filesystem is NOT visible except a read-only
/usr so the system Python can start. In particular the app directory, ``.env``
and the user's home are invisible to the code. Plus a wall-clock timeout, a CPU
limit, an address-space limit and a cap on how much output it can write.

Two processes run inside the sandbox:

* the DRIVER holds the test cases, the expected values and the result marker,
  compares answers itself, and prints the one result line the server trusts;
* the WORKER runs the student's code. It is only ever asked "call the function
  with these arguments" and answers with the return value. It never receives
  expected values, so it cannot print them or fake a passing result.

Known limits (documented, not hidden): the worker still sees the arguments of
each case it is asked to run, so hidden *inputs* are visible to a student who
writes code to record them (their output is dropped, not shown); a student can
also hard-code answers. Grading is for formative practice, not assessment. There
is no process-count limit; a fork bomb is stopped by the wall-clock kill.
"""
from __future__ import annotations

import json
import os
import secrets
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

PYTHON = "/usr/bin/python3"
MAX_OUTPUT_BYTES = 1 << 20      # 1 MiB of harness output at most
MAX_MEMORY_BYTES = 1 << 30      # 1 GiB address space per process
MARK = "@@RESULT@@"

# Each process lowers its own limits first thing. (No preexec_fn: the Python docs
# call it unsafe in a multithreaded server.) Tokens are filled in by _prelude().
PRELUDE = r'''
import resource
for _res, _val in ((resource.RLIMIT_AS, @AS@), (resource.RLIMIT_FSIZE, @FSIZE@),
                   (resource.RLIMIT_CORE, 0), (resource.RLIMIT_CPU, @CPU@)):
    try:
        resource.setrlimit(_res, (_val, _val))
    except (ValueError, OSError):
        pass
'''

WORKER = r'''
import io, json, os, signal, sys, traceback

ctl = sys.stdin.buffer                       # requests: one JSON object per line
proto = os.fdopen(os.dup(1), "wb", buffering=0)
_null = os.open(os.devnull, os.O_RDWR)
os.dup2(_null, 1)
os.dup2(_null, 2)
out_buf = io.StringIO()


def _timeout(signum, frame):
    raise TimeoutError("time limit exceeded")


signal.signal(signal.SIGALRM, _timeout)


def _describe(exc):
    if isinstance(exc, SyntaxError):
        return "SyntaxError: %s (line %s)" % (exc.msg, exc.lineno)
    line = None
    for fr in traceback.extract_tb(exc.__traceback__):
        if fr.filename == "<student>":
            line = fr.lineno
    where = " (line %s)" % line if line else ""
    return "%s: %s%s" % (type(exc).__name__, str(exc)[:200], where)


def send(obj):
    proto.write(json.dumps(obj).encode() + b"\n")


ns = {"__name__": "__student__"}
init = json.loads(ctl.readline())
sys.stdin = io.StringIO(init.get("stdin") or "")
sys.stdout = out_buf
sys.stderr = out_buf
err = None
try:
    signal.setitimer(signal.ITIMER_REAL, init["exec_timeout"])
    exec(compile(init["code"], "<student>", "exec"), ns)
    signal.setitimer(signal.ITIMER_REAL, 0)
except BaseException as exc:
    signal.setitimer(signal.ITIMER_REAL, 0)
    err = _describe(exc)
send({"id": 0, "error": err})

while True:
    line = ctl.readline()
    if not line:
        break
    msg = json.loads(line)
    if msg["op"] == "flush":
        text = out_buf.getvalue()[:8000]
        out_buf.seek(0)
        out_buf.truncate(0)
        send({"id": msg["id"], "stdout": text})
        continue
    reply = {"id": msg["id"], "error": None}
    fn = ns.get(msg["entry_point"])
    if msg["op"] == "defined":
        if not callable(fn):
            reply["error"] = "function '%s' is not defined" % msg["entry_point"]
        send(reply)
        continue
    if not callable(fn):
        reply["error"] = "function '%s' is not defined" % msg["entry_point"]
    else:
        try:
            signal.setitimer(signal.ITIMER_REAL, msg["case_timeout"])
            got = fn(*msg["args"])
            signal.setitimer(signal.ITIMER_REAL, 0)
            try:
                reply["got"] = json.loads(json.dumps(got))
            except (TypeError, ValueError):
                reply["error"] = "return value must be a plain list/dict/number/string/bool/None"
                reply["got_repr"] = repr(got)[:200]
        except BaseException as exc:
            signal.setitimer(signal.ITIMER_REAL, 0)
            reply["error"] = _describe(exc)
    send(reply)
'''

DRIVER = r'''
import copy, json, math, os, select, subprocess, sys, time

try:                                            # keep the worker (same uid) out of our memory
    import ctypes
    ctypes.CDLL(None).prctl(4, 0, 0, 0, 0)      # PR_SET_DUMPABLE = 0
except Exception:
    pass

payload = json.loads(sys.stdin.read())
mark = payload["mark"]
T0 = time.monotonic()
MAXBUF = 1 << 20


def _eq(a, b):
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_eq(x, y) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_eq(a[k], b[k]) for k in a)
    return a == b


def _clip(value, n=200):
    text = repr(value)
    return text if len(text) <= n else text[:n] + "..."


worker = subprocess.Popen(
    [sys.executable, "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "worker.py")],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    close_fds=True, bufsize=0)
buf = b""
last_id = 0


def _text(value, n):
    """Worker replies are untrusted: only ever pass on a bounded string (or None)."""
    return None if value is None else str(value)[:n]


def send(obj):
    try:
        worker.stdin.write(json.dumps(obj).encode() + b"\n")
        return True
    except (BrokenPipeError, OSError):
        return False


def wait_for(want, wait):
    """The worker's reply with this id, or None on timeout / crash / flood."""
    global buf
    deadline = time.monotonic() + wait
    while True:
        while b"\n" in buf:
            line, _, buf = buf.partition(b"\n")
            try:
                reply = json.loads(line)
            except ValueError:
                continue
            if isinstance(reply, dict) and reply.get("id") == want:
                return reply
        left = deadline - time.monotonic()
        if left <= 0 or len(buf) > MAXBUF:
            return None
        if not select.select([worker.stdout], [], [], left)[0]:
            return None
        chunk = os.read(worker.stdout.fileno(), 65536)
        if not chunk:
            return None
        buf += chunk


def ask(msg, wait):
    global last_id
    last_id += 1
    msg["id"] = last_id
    return wait_for(last_id, wait) if send(msg) else None


result = {"mode": payload["mode"], "error": None, "cases": [], "stdout": ""}
alive = True
try:
    send({"code": payload["code"], "stdin": payload.get("stdin") or "",
          "exec_timeout": payload["exec_timeout"]})
    init = wait_for(0, payload["exec_timeout"] + 1.0)
    if init is None:
        result["error"] = "TimeoutError: time limit exceeded"
        alive = False
    else:
        result["error"] = _text(init.get("error"), 300)

    if payload["mode"] == "tests" and result["error"] is None and alive:
        chk = ask({"op": "defined", "entry_point": payload["entry_point"]}, 2.0)
        result["error"] = _text((chk or {}).get("error"), 300) or (None if chk else "TimeoutError: time limit exceeded")
    cases = payload["cases"] if payload["mode"] == "tests" and result["error"] is None else []
    order = ([i for i, c in enumerate(cases) if c["visible"]]
             + [i for i, c in enumerate(cases) if not c["visible"]])
    n_visible = sum(1 for c in cases if c["visible"])
    results = [None] * len(cases)

    def take_output():
        r = ask({"op": "flush"}, 2.0) if alive else None
        return _text((r or {}).get("stdout"), 8000) or ""

    for pos, i in enumerate(order):
        if pos == n_visible:                  # visible cases done: keep the output so far;
            result["stdout"] = take_output()  # whatever hidden cases print is never returned
        entry = results[i] = {"ok": False, "got": None, "error": None}
        if not alive or time.monotonic() - T0 > payload["budget"]:
            entry["error"] = "time limit exceeded"
            alive = False
            continue
        case = cases[i]
        r = ask({"op": "case", "entry_point": payload["entry_point"],
                 "args": copy.deepcopy(case["args"]), "case_timeout": payload["case_timeout"]},
                payload["case_timeout"] + 1.0)
        if r is None:
            entry["error"] = "TimeoutError: time limit exceeded"
            alive = False
        elif r.get("error"):
            entry["error"] = _text(r["error"], 300)
            entry["got"] = _text(r.get("got_repr"), 200)
        else:
            entry["got"] = _clip(r.get("got"))
            entry["ok"] = _eq(r.get("got"), case["expected"])
    if n_visible == len(cases):               # no hidden cases (or no cases at all)
        result["stdout"] = take_output()
    result["cases"] = results
finally:
    try:
        worker.kill()
    except Exception:
        pass
print(mark + json.dumps(result))
'''


class SandboxUnavailable(RuntimeError):
    """No isolation is available and unsafe execution was not allowed."""


@dataclass
class SandboxResult:
    completed: bool                      # the harness produced a result
    data: dict[str, Any] = field(default_factory=dict)
    timed_out: bool = False
    detail: str = ""


def sandbox_mode(allow_unsafe: bool = False) -> str:
    if shutil.which("bwrap") and Path(PYTHON).exists():
        return "bwrap"
    return "unsafe" if allow_unsafe else "unavailable"


def _prelude(timeout_s: float) -> str:
    return (PRELUDE.replace("@AS@", str(MAX_MEMORY_BYTES)).replace("@FSIZE@", str(MAX_OUTPUT_BYTES))
            .replace("@CPU@", str(int(timeout_s) + 3)))


def _bwrap_command(workdir: str) -> list[str]:
    cmd = [
        shutil.which("bwrap") or "bwrap",
        "--unshare-all", "--die-with-parent", "--new-session",
        "--ro-bind", "/usr", "/usr",
        "--symlink", "usr/bin", "/bin",
        "--symlink", "usr/lib", "/lib",
    ]
    if os.path.lexists("/lib64"):
        cmd += ["--symlink", "usr/lib64", "/lib64"]
    cmd += [
        "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp",
        "--ro-bind", workdir, "/tmp/work", "--chdir", "/tmp/work",
        "--clearenv", "--setenv", "PATH", "/usr/bin",
        "--setenv", "PYTHONDONTWRITEBYTECODE", "1",
        PYTHON, "-I", "/tmp/work/harness.py",
    ]
    return cmd


def run_harness(
    payload: dict[str, Any], *, timeout_s: float = 6.0, allow_unsafe: bool = False
) -> SandboxResult:
    mode = sandbox_mode(allow_unsafe)
    if mode == "unavailable":
        raise SandboxUnavailable(
            "bubblewrap (bwrap) is not installed, so student code cannot be run safely"
        )
    mark = MARK + secrets.token_hex(8) + ":"
    body = dict(payload)
    body["mark"] = mark
    body.setdefault("cases", [])
    body.setdefault("exec_timeout", max(0.5, timeout_s - 2.0))
    body.setdefault("case_timeout", min(2.0, body["exec_timeout"]))
    body.setdefault("budget", max(1.0, timeout_s - 0.5))

    with tempfile.TemporaryDirectory(prefix="tutor-sbx-") as tmp:
        prelude = _prelude(timeout_s)
        (Path(tmp) / "harness.py").write_text(prelude + DRIVER, encoding="utf-8")
        (Path(tmp) / "worker.py").write_text(prelude + WORKER, encoding="utf-8")
        os.chmod(tmp, 0o755)
        for name in ("harness.py", "worker.py"):
            (Path(tmp) / name).chmod(0o644)
        cmd = _bwrap_command(tmp) if mode == "bwrap" else [PYTHON, "-I", str(Path(tmp) / "harness.py")]
        with tempfile.TemporaryFile() as out:
            try:
                proc = subprocess.run(
                    cmd, input=json.dumps(body).encode(), stdout=out,
                    stderr=subprocess.DEVNULL, timeout=timeout_s + 1.0,
                    env={}, cwd=tmp if mode != "bwrap" else None,
                )
            except subprocess.TimeoutExpired:
                return SandboxResult(False, timed_out=True, detail="time limit exceeded")
            out.seek(0)
            raw = out.read(MAX_OUTPUT_BYTES + 1).decode("utf-8", "replace")

    for line in reversed(raw.splitlines()):
        if line.startswith(mark):
            try:
                return SandboxResult(True, data=json.loads(line[len(mark):]))
            except ValueError:
                break
    return SandboxResult(
        False, detail=f"no result from sandbox (exit code {proc.returncode})"
    )
