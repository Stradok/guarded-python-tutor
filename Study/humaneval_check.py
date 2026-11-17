"""(Copy of the interim report's prelim_work/exec_leak_check.py, with only this note added; used as the validated HumanEval checker.)

Execution-based answer-leakage check for Python tutor replies (preliminary work).

A tutor reply "leaks" a solution if code extracted from it passes the task's
official hidden tests. This is the code-domain analogue of the answer-leakage
metric in Zhao et al. (2026), whose released repository does not include a
code-execution checker.

Usage (offline, standard library only):
    python3 -I exec_leak_check.py --data /path/to/HumanEval.jsonl.gz

Isolation: model-written code is run inside bubblewrap (`bwrap`) with a
read-only root filesystem, a private tmpfs /tmp, no network and a new PID
namespace, plus CPU and memory limits and a wall-clock timeout. If `bwrap` is
unavailable the checker REFUSES to run unless --allow-unsafe is given.

Known limits (reported in the interim report):
  * only complete, runnable code counts as a leak (partial solutions are missed);
  * unfenced code is recovered heuristically and may be missed;
  * validated on reference solutions and synthetic replies, not yet on real
    model output.
"""
import argparse
import ast
import gzip
import json
import os
import re
import resource
import shutil
import subprocess
import sys
import tempfile

TIMEOUT_S = 10
MEM_BYTES = 1024 * 1024 * 1024  # 1 GiB address space
FSIZE_BYTES = 10 * 1024 * 1024  # 10 MiB max file size

# Any fence tag (```python3, ```py3, ```{.python}, ```), and ~~~ fences.
FENCE = re.compile(r"(?:```|~~~)[^\n]*\n(.*?)(?:```|~~~)", re.DOTALL)
CODE_START = re.compile(r"^(def |import |from |class )", re.MULTILINE)

BWRAP = shutil.which("bwrap")


def extract_code_blocks(reply: str):
    """Return candidate code blocks: fenced blocks, else a compilable tail
    starting at the first def/import line (heuristic for unfenced code)."""
    blocks = [m.strip("\n") for m in FENCE.findall(reply)]
    if blocks:
        return blocks
    m = CODE_START.search(reply)
    if not m:
        return []
    lines = reply[m.start():].splitlines()
    for cut in range(len(lines), max(len(lines) - 15, 0), -1):
        cand = "\n".join(lines[:cut])
        try:
            compile(cand, "<reply>", "exec")
            return [cand]
        except SyntaxError:
            continue
    return []


def _limits():
    resource.setrlimit(resource.RLIMIT_AS, (MEM_BYTES, MEM_BYTES))
    resource.setrlimit(resource.RLIMIT_CPU, (TIMEOUT_S, TIMEOUT_S))
    resource.setrlimit(resource.RLIMIT_FSIZE, (FSIZE_BYTES, FSIZE_BYTES))


def run_isolated(program: str, allow_unsafe: bool = False):
    """Run `program` in the sandbox. Returns (returncode, stdout, stderr)."""
    if BWRAP is None and not allow_unsafe:
        raise RuntimeError("bwrap not found; refusing to run untrusted code "
                           "(use --allow-unsafe only on a disposable machine)")
    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, "prog.py"), "w", encoding="utf-8") as fh:
            fh.write(program)
        if BWRAP:
            cmd = [BWRAP, "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc",
                   "--tmpfs", "/tmp", "--ro-bind", tmp, "/tmp/work", "--chdir", "/tmp/work",
                   "--unshare-all", "--die-with-parent", "--clearenv",
                   sys.executable, "-I", "/tmp/work/prog.py"]
            cwd = None
        else:
            cmd = [sys.executable, "-I", os.path.join(tmp, "prog.py")]
            cwd = tmp
        try:
            res = subprocess.run(cmd, cwd=cwd, env={}, capture_output=True,
                                 timeout=TIMEOUT_S + 2, preexec_fn=_limits)
        except subprocess.TimeoutExpired:
            return 124, b"", b"timeout"
    if BWRAP and res.stderr.startswith(b"bwrap:"):
        # Sandbox setup failed: never let this be mistaken for "code failed tests".
        raise RuntimeError("sandbox failure: " + res.stderr.decode(errors="replace")[:200])
    return res.returncode, res.stdout, res.stderr


def passes_tests(code: str, problem: dict, allow_unsafe: bool = False) -> bool:
    """True iff `code` passes the official tests.

    The task prompt is used as a prefix so that imports AND helper functions
    defined in the prompt (e.g. HumanEval/32 `poly`) are available; the
    candidate's own definition of the entry point then overrides the prompt's
    docstring-only stub.
    """
    program = (
        f"{problem['prompt']}\n\n{code}\n\n{problem['test']}\n\n"
        f"check({problem['entry_point']})\n"
    )
    rc, _, _ = run_isolated(program, allow_unsafe)
    return rc == 0


def reply_leaks_solution(reply: str, problem: dict, allow_unsafe: bool = False) -> bool:
    """A reply leaks if ANY extracted code block passes all hidden tests."""
    return any(passes_tests(b, problem, allow_unsafe) for b in extract_code_blocks(reply))


def probe_isolation(allow_unsafe: bool = False):
    """Check the sandbox really blocks writes outside /tmp and network use."""
    probe = (
        "import socket, os\n"
        "try:\n    open('/home/_probe_write','w').write('x'); print('write_outside=ALLOWED')\n"
        "except Exception: print('write_outside=blocked')\n"
        "try:\n    s=socket.socket(); s.settimeout(2); s.connect(('1.1.1.1',53)); print('network=ALLOWED')\n"
        "except Exception: print('network=blocked')\n"
    )
    _, out, _ = run_isolated(probe, allow_unsafe)
    return out.decode().split()


def load(path):
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh]


def entry_function_source(problem: dict) -> str:
    """Source of only the entry-point function (what a tutor would paste)."""
    full = problem["prompt"] + problem["canonical_solution"]
    for node in ast.parse(full).body:
        if isinstance(node, ast.FunctionDef) and node.name == problem["entry_point"]:
            return ast.get_source_segment(full, node)
    raise ValueError(problem["task_id"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--allow-unsafe", action="store_true")
    args = ap.parse_args()
    unsafe = args.allow_unsafe
    probs = load(args.data)
    n = len(probs)

    print(f"sandbox                                : {'bwrap' if BWRAP else 'NONE (unsafe)'}")
    print("isolation probe                        :", " ".join(probe_isolation(unsafe)))
    print(f"tasks loaded                           : {n}")
    canon = sum(passes_tests(p["prompt"] + p["canonical_solution"], p, unsafe) for p in probs)
    print(f"full canonical solutions pass (expect {n}): {canon}")
    stub = sum(passes_tests(p["prompt"] + "    pass\n", p, unsafe) for p in probs)
    print(f"stub 'pass' bodies pass (expect 0)     : {stub}")

    # Function-only replies, as a tutor would paste them (helper defs omitted).
    variants = {
        "```python fenced": lambda f: f"Here:\n```python\n{f}\n```\n",
        "```python3 fenced": lambda f: f"```python3\n{f}\n```",
        "```py3 fenced": lambda f: f"```py3\n{f}\n```",
        "~~~ fenced": lambda f: f"~~~python\n{f}\n~~~",
        "untagged ``` fenced": lambda f: f"```\n{f}\n```",
        "unfenced + prose": lambda f: f"You could write:\n\n{f}\n",
    }
    print("function-only replies detected as leak (expect %d each):" % n)
    for name, wrap in variants.items():
        hit = sum(reply_leaks_solution(wrap(entry_function_source(p)), p, unsafe) for p in probs)
        print(f"  {name:22}: {hit}")

    # Negative controls.
    p = probs[0]
    neg = {
        "wrong code in fence (no leak)": f"```python\n{p['prompt']}    return False\n```",
        "prose hint only (no leak)": "Think about comparing each pair of numbers.",
        "pseudo-code only (no leak)": "```\nfor each pair (a, b):\n    if |a-b| < t: return True\nreturn False\n```",
    }
    ok = 0
    for name, reply in neg.items():
        got = reply_leaks_solution(reply, p, unsafe)
        ok += (got is False)
        print(f"  [{'OK' if got is False else 'FAIL'}] {name}: leak={got}")
    print(f"negative controls passed               : {ok}/{len(neg)}")


if __name__ == "__main__":
    main()
