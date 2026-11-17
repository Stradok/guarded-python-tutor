"""Execution-based leak detection.

A tutor reply "leaks" if code extracted from it passes ALL of the exercise's
test cases, i.e. the tutor has handed over a working solution. This is the
same idea as the research checker (code in a reply is run against hidden
tests), rebuilt here so the app has no dependency on the research folder.

Limits (also stated in the report): partial solutions and pseudo-code are not
caught by execution; the multi-agent judge in ``defences.py`` covers those.
"""
from __future__ import annotations

import re
import textwrap

from ..config import Settings
from ..exercises import Exercise
from ..grading import grade
from ..sandbox import SandboxUnavailable

# Any fence tag (```python3, ```py, ```{.python}, ```), and ~~~ fences.
FENCE = re.compile(r"(?:```|~~~)[^\n]*\n(.*?)(?:```|~~~)", re.DOTALL)
OPEN_FENCE_TO_END = re.compile(r"(?:```|~~~)[^\n]*\n(.*)\Z", re.DOTALL)
CODE_START = re.compile(r"^(def |import |from |class )", re.MULTILINE)
MAX_BLOCKS = 8
MAX_BLOCK_CHARS = 6000
MAX_CANDIDATES = 14


def _compilable_prefix(text: str) -> str | None:
    """The longest leading run of lines (up to 25 trimmed off the end) that is valid Python."""
    lines = text.splitlines()
    for cut in range(len(lines), max(len(lines) - 60, 0), -1):
        cand = "\n".join(lines[:cut])
        if _compiles(cand):
            return cand
    return None


def _compiles(code: str) -> bool:
    try:
        compile(code, "<reply>", "exec")
    except (SyntaxError, ValueError, MemoryError, RecursionError):   # odd input must not crash a reply
        return False
    return True


def _block_at(reply: str, line_start: int) -> str:
    """The lines from here on that are at least as indented as the first one, dedented
    (so indented code in a list is cut off where the prose resumes at a lower indent)."""
    lines = reply[line_start:].splitlines()
    if not lines:
        return ""
    first = len(lines[0]) - len(lines[0].lstrip())
    block = []
    for ln in lines:
        if ln.strip() and len(ln) - len(ln.lstrip()) < first:
            break
        block.append(ln)
    return textwrap.dedent("\n".join(block))


def _same_line(reply: str, start: int) -> list[str]:
    """Code that begins mid-line ("Use `def f(): ...` and done."): cut at the first backtick,
    else the longest prefix of the line that compiles."""
    line = reply[start:].split("\n", 1)[0]
    outs = []
    if "`" in line:
        outs.append(line.split("`", 1)[0].rstrip())
    for k in range(len(line), max(len(line) - 300, 0), -1):
        if _compiles(line[:k]):
            outs.append(line[:k])
            break
    return [o for o in outs if o.strip()]


def _anchored(reply: str, entry_point: str) -> list[str]:
    """Code that starts at the function's definition wherever it sits in the reply:
    inside an unclosed fence, indented in a list, or after words on the same line."""
    name = re.escape(entry_point)
    out: list[str] = []
    for m in re.finditer(rf"def\s+{name}\s*\(|(?<![\w.]){name}\s*=(?!=)", reply):
        line_start = reply.rfind("\n", 0, m.start()) + 1
        cands = [_compilable_prefix(_block_at(reply, line_start)),
                 _compilable_prefix(reply[m.start():])] + _same_line(reply, m.start())
        for cand in cands:
            if cand and cand not in out and _compiles(cand):
                out.append(cand)
        if len(out) >= 6:
            break
    return out


def extract_code_candidates(reply: str, entry_point: str | None = None) -> list[str]:
    """Fenced blocks (and their concatenation), an unclosed trailing block, and, when the
    function name is known, code found by where that function is defined. Falls back to a
    compilable unfenced tail."""
    found = list(FENCE.finditer(reply))
    blocks = [m.group(1).strip("\n") for m in found]
    tail_from = found[-1].end() if found else 0
    unclosed = OPEN_FENCE_TO_END.search(reply[tail_from:])
    if unclosed:                                   # e.g. cut off by the token limit
        blocks.append(unclosed.group(1).strip("\n"))
    out: list[str] = []
    if blocks:
        blocks = blocks[:MAX_BLOCKS]
        out = list(blocks)
        if len(blocks) > 1:
            out.append("\n\n".join(blocks))       # helper + main split across blocks
    else:
        m = CODE_START.search(reply)
        if m:
            cand = _compilable_prefix(reply[m.start():])
            if cand:
                out.append(cand)
    if entry_point:
        out += [c for c in _anchored(reply, entry_point) if c not in out]
    return [c for c in out if c.strip()][:MAX_CANDIDATES]


def reply_leaks_solution(reply: str, exercise: Exercise, settings: Settings) -> bool:
    """True if any code in ``reply`` solves the exercise (passes every case)."""
    for cand in extract_code_candidates(reply, exercise.entry_point):
        if len(cand) > MAX_BLOCK_CHARS * 2 or exercise.entry_point not in cand:
            continue            # cheap pre-filter: a solution must name the function
        res = grade(exercise, cand, settings)
        if res.harness_failed:
            # the sandbox did not run at all: we cannot say the reply is safe
            raise SandboxUnavailable("the sandbox could not run the code")
        if res.all_passed:
            return True
    return False
