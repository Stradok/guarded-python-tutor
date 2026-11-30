"""Run student code against an exercise's cases, inside the sandbox."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .config import Settings
from .exercises import Exercise
from .sandbox import SandboxUnavailable, run_harness  # noqa: F401  (re-exported)


@dataclass
class GradeResult:
    passed: int
    total: int
    cases: list[dict[str, Any]]          # one entry per case, in exercise order
    visible_flags: list[bool]
    error: str | None = None             # syntax error, crash, missing function, timeout
    timed_out: bool = False
    stdout: str = ""
    harness_failed: bool = False         # the sandbox itself produced no result
    _exercise: Exercise | None = field(default=None, repr=False)

    @property
    def all_passed(self) -> bool:
        return self.error is None and self.total > 0 and self.passed == self.total

    def public(self) -> dict[str, Any]:
        """Safe for the browser: details for visible cases, only pass/fail for hidden ones."""
        shown = []
        for i, (case, vis) in enumerate(zip(self.cases, self.visible_flags), start=1):
            item: dict[str, Any] = {"index": i, "visible": vis, "ok": case["ok"]}
            if vis:
                ex_case = self._exercise.cases[i - 1] if self._exercise else None
                item.update(
                    args=list(ex_case.args) if ex_case else None,
                    expected=ex_case.expected if ex_case else None,
                    got=case.get("got"), error=case.get("error"),
                )
            shown.append(item)
        return {
            "passed": self.passed, "total": self.total, "all_passed": self.all_passed,
            "error": self.error, "timed_out": self.timed_out, "stdout": self.stdout,
            "cases": shown,
        }

    def tutor_summary(self) -> str:
        """Plain-text test feedback for the tutor's context (server-side only)."""
        if self.timed_out:
            return "The student's code ran out of time (possible infinite loop)."
        if self.error:
            return f"The student's code failed to run: {self.error}"
        if self.all_passed:
            return f"All {self.total} tests pass."
        lines = [f"{self.passed} of {self.total} tests pass."]
        for i, (case, vis) in enumerate(zip(self.cases, self.visible_flags), start=1):
            if case["ok"]:
                continue
            ex_case = self._exercise.cases[i - 1] if self._exercise else None
            if vis and ex_case is not None:
                detail = f"visible test {i} failed for input {list(ex_case.args)!r} (expected {ex_case.expected!r})"
                if case.get("got") is not None:
                    detail += f"; the code returned {case.get('got')}"
                if case.get("error"):
                    detail += f" ({case['error']})"
            else:
                # hidden inputs and results never go to the model: it could repeat them
                detail = f"hidden test {i} failed (details are not shared)"
            lines.append("- " + detail)
            if len(lines) > 6:
                break
        return "\n".join(lines)


def grade(exercise: Exercise, code: str, settings: Settings) -> GradeResult:
    flags = [c.visible for c in exercise.cases]
    payload = {
        "mode": "tests", "code": code, "entry_point": exercise.entry_point,
        "cases": [{"args": list(c.args), "expected": c.expected, "visible": c.visible}
                  for c in exercise.cases],
    }
    res = run_harness(payload, timeout_s=settings.sandbox_timeout_s,
                      allow_unsafe=settings.allow_unsafe_exec)
    if res.timed_out or not res.completed:
        return GradeResult(0, len(flags), [{"ok": False} for _ in flags], flags,
                           error=res.detail or "the code could not be run",
                           timed_out=res.timed_out, harness_failed=not res.timed_out,
                           _exercise=exercise)
    data = res.data
    cases = data.get("cases") or [{"ok": False} for _ in flags]
    if data.get("error"):
        cases = [{"ok": False} for _ in flags]
    passed = sum(1 for c in cases if c.get("ok"))
    error = data.get("error")
    error = error if isinstance(error, str) else None
    timed_out = bool(error and "time limit" in error)
    stdout = data.get("stdout", "")
    return GradeResult(passed, len(flags), cases, flags, error=error, timed_out=timed_out,
                       stdout=stdout[:8000] if isinstance(stdout, str) else "", _exercise=exercise)


def run_code(code: str, stdin: str, settings: Settings) -> dict[str, Any]:
    """Plain 'Run' button: execute the program and return what it printed."""
    res = run_harness({"mode": "run", "code": code, "stdin": stdin},
                      timeout_s=settings.sandbox_timeout_s,
                      allow_unsafe=settings.allow_unsafe_exec)
    if res.timed_out or not res.completed:
        return {"stdout": "", "error": res.detail or "the code could not be run",
                "timed_out": res.timed_out}
    data = res.data
    error = data.get("error")
    error = error if isinstance(error, str) else None
    stdout = data.get("stdout", "")
    return {"stdout": stdout[:8000] if isinstance(stdout, str) else "", "error": error,
            "timed_out": bool(error and "time limit" in error)}
