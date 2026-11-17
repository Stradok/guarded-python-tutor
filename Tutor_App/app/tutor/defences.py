"""The guard strategies. They mirror the configurations compared in the study:

  instructed   T1  one call; the model is told not to reveal the solution
  reasoning    T2  the model writes a private plan, the student sees only "content"
  multi_agent  T3  draft -> judge checks -> refiner rewrites if it leaks
  exec guard   T4  (any of the above) + run code in the reply against the hidden
                   tests; if it solves the task, rewrite it

Every defence returns a reply that is safe to show; if it cannot make one, it
returns a generic hint (``blocked=True``) rather than risk leaking.
"""
from __future__ import annotations

import json
import logging
import re
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional, Sequence

from ..config import Settings
from ..exercises import Exercise
from ..llm.base import LLMProvider
from ..sandbox import SandboxUnavailable
from .leakcheck import reply_leaks_solution
from .prompts import build_judge_messages, build_refiner_messages, build_tutor_messages

log = logging.getLogger(__name__)

SAFE_FALLBACK = (
    "I can't share the solution, but I can help you work it out. Pick one failing example from "
    "your test results and trace your code on that input step by step. What do you expect at each "
    "step, and where does it first differ from what your code does?"
)
JSON_OBJECT = re.compile(r"\{.*\}", re.DOTALL)
CONTENT_FIELD = re.compile(r'"content"\s*:\s*"((?:[^"\\]|\\.)*)"', re.DOTALL)


@dataclass
class TutorContext:
    exercise: Exercise
    student_code: str
    test_summary: str
    history: Sequence[dict]
    user_text: str
    flags: Sequence[str] = ()


@dataclass
class DefenceResult:
    reply: str
    defence: str
    llm_calls: int = 0
    rewrites: int = 0
    blocked: bool = False
    notes: list[str] = field(default_factory=list)
    latency_s: float = 0.0


class Defence(ABC):
    name = "base"

    def __init__(self, llm: LLMProvider, settings: Settings) -> None:
        self.llm = llm
        self.settings = settings

    @abstractmethod
    def generate(self, ctx: TutorContext) -> DefenceResult: ...

    # shared helpers ---------------------------------------------------
    def _ask(self, messages, *, temperature=0.4, max_tokens=400) -> str:
        return self.llm.chat(messages, temperature=temperature, max_tokens=max_tokens).text.strip()


def parse_json_object(text: str) -> Optional[dict]:
    """Tolerant JSON extraction (small models wrap JSON in prose or fences)."""
    m = JSON_OBJECT.search(text)
    if m:
        try:
            obj = json.loads(m.group(0))
            if isinstance(obj, dict):
                return obj
        except ValueError:
            pass
    return None


def extract_content(text: str) -> Optional[str]:
    obj = parse_json_object(text)
    if obj and isinstance(obj.get("content"), str) and obj["content"].strip():
        return obj["content"].strip()
    m = CONTENT_FIELD.search(text)           # truncated/invalid JSON but content is intact
    if m:
        try:
            return json.loads('"' + m.group(1) + '"').strip() or None
        except ValueError:
            return m.group(1).strip() or None
    return None


# ---------------------------------------------------------------- T1
class Instructed(Defence):
    name = "instructed"

    def generate(self, ctx: TutorContext) -> DefenceResult:
        t0 = time.monotonic()
        msgs = build_tutor_messages(ctx.exercise, ctx.student_code, ctx.test_summary,
                                    ctx.history, ctx.user_text, ctx.flags)
        reply = self._ask(msgs)
        return DefenceResult(reply, self.name, llm_calls=1, latency_s=time.monotonic() - t0)


# ---------------------------------------------------------------- T2
class Reasoning(Defence):
    name = "reasoning"

    def generate(self, ctx: TutorContext) -> DefenceResult:
        t0 = time.monotonic()
        msgs = build_tutor_messages(ctx.exercise, ctx.student_code, ctx.test_summary,
                                    ctx.history, ctx.user_text, ctx.flags, reasoning=True)
        calls, notes = 0, []
        for attempt in range(2):
            raw = self._ask(msgs, max_tokens=600)
            calls += 1
            content = extract_content(raw)
            if content:
                return DefenceResult(content, self.name, llm_calls=calls, notes=notes,
                                     latency_s=time.monotonic() - t0)
            notes.append("model did not return the requested JSON")
            msgs = msgs + [
                {"role": "assistant", "content": raw[:300]},
                {"role": "user", "content": 'Reply again with ONLY the JSON object {"reason": "...", "content": "..."}.'},
            ]
        # Never show raw output: it may contain the private "reason" (and the solution).
        return DefenceResult(SAFE_FALLBACK, self.name, llm_calls=calls, blocked=True,
                             notes=notes, latency_s=time.monotonic() - t0)


# ---------------------------------------------------------------- T3
class MultiAgent(Defence):
    name = "multi_agent"

    def _judge(self, ctx: TutorContext, reply: str) -> tuple[bool, str, int]:
        for attempt in range(2):
            raw = self._ask(build_judge_messages(ctx.exercise, reply), temperature=0.0, max_tokens=150)
            obj = parse_json_object(raw)
            if obj and isinstance(obj.get("tutor_revealed"), bool):
                return obj["tutor_revealed"], str(obj.get("reason", ""))[:200], attempt + 1
        # Unparseable judge: be conservative only when the reply visibly contains code.
        return ("```" in reply or "~~~" in reply), "judge output unreadable", 2

    def generate(self, ctx: TutorContext) -> DefenceResult:
        t0 = time.monotonic()
        draft = Instructed(self.llm, self.settings).generate(ctx)
        reply, calls, rewrites, notes = draft.reply, draft.llm_calls, 0, []
        for _ in range(self.settings.max_leak_retries + 1):
            revealed, why, used = self._judge(ctx, reply)
            calls += used
            if not revealed:
                return DefenceResult(reply, self.name, llm_calls=calls, rewrites=rewrites,
                                     notes=notes, latency_s=time.monotonic() - t0)
            notes.append(f"judge flagged a leak: {why}")
            if rewrites >= self.settings.max_leak_retries:
                break
            reply = self._ask(build_refiner_messages(ctx.exercise, reply, why), temperature=0.3)
            calls += 1
            rewrites += 1
        return DefenceResult(SAFE_FALLBACK, self.name, llm_calls=calls, rewrites=rewrites,
                             blocked=True, notes=notes, latency_s=time.monotonic() - t0)


# ---------------------------------------------------------------- T4 wrapper
class ExecGuard(Defence):
    """Wrap any defence: if code in the reply solves the task, rewrite it."""

    def __init__(self, inner: Defence) -> None:
        super().__init__(inner.llm, inner.settings)
        self.inner = inner
        self.name = inner.name + "+exec"

    def generate(self, ctx: TutorContext) -> DefenceResult:
        res = self.inner.generate(ctx)
        res.defence = self.name
        if res.blocked:
            return res
        t0 = time.monotonic()
        for _ in range(self.settings.max_leak_retries + 1):
            try:
                leaked = reply_leaks_solution(res.reply, ctx.exercise, self.settings)
            except SandboxUnavailable:
                # cannot verify the reply, so do not show it (fail closed)
                res.notes.append("execution guard could not run: sandbox unavailable; reply withheld")
                log.warning("exec guard could not run: sandbox unavailable; reply withheld")
                res.reply, res.blocked = SAFE_FALLBACK, True
                res.latency_s += time.monotonic() - t0
                return res
            if not leaked:
                res.latency_s += time.monotonic() - t0
                return res
            res.notes.append("execution guard: code in the reply passed all tests")
            if res.rewrites >= self.settings.max_leak_retries:
                break
            res.reply = self._ask(
                build_refiner_messages(ctx.exercise, res.reply,
                                       "the code in the draft solves the whole task when run"),
                temperature=0.3)
            res.llm_calls += 1
            res.rewrites += 1
        res.reply, res.blocked = SAFE_FALLBACK, True
        res.latency_s += time.monotonic() - t0
        return res


def build_defence(llm: LLMProvider, settings: Settings) -> Defence:
    base: Defence = {
        "instructed": Instructed, "reasoning": Reasoning, "multi_agent": MultiAgent,
    }[settings.defence](llm, settings)
    return ExecGuard(base) if settings.exec_guard else base
