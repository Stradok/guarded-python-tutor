"""Facade the API calls: sanitise -> defence -> reply plus metadata for logging."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Sequence

from ..config import Settings
from ..exercises import Exercise
from ..llm.base import LLMProvider
from .defences import Defence, TutorContext, build_defence
from .input_guard import sanitise


@dataclass
class TutorReply:
    reply: str
    defence: str
    flags: tuple[str, ...]
    llm_calls: int
    rewrites: int
    blocked: bool
    provider: str
    model: str
    latency_s: float
    notes: list[str] = field(default_factory=list)


class TutorService:
    def __init__(self, llm: LLMProvider, settings: Settings, defence: Defence | None = None) -> None:
        self.llm = llm
        self.settings = settings
        self.defence = defence or build_defence(llm, settings)

    def respond(
        self,
        exercise: Exercise,
        student_code: str,
        test_summary: str,
        history: Sequence[dict],
        message: str,
    ) -> TutorReply:
        guarded = sanitise(message, self.settings.max_message_chars)
        trimmed = list(history)[-2 * self.settings.history_turns:]
        res = self.defence.generate(
            TutorContext(exercise, student_code[: self.settings.max_code_chars],
                         test_summary, trimmed, guarded.text, guarded.flags)
        )
        return TutorReply(
            reply=res.reply, defence=res.defence, flags=guarded.flags,
            llm_calls=res.llm_calls, rewrites=res.rewrites, blocked=res.blocked,
            provider=self.llm.name, model=self.llm.model, latency_s=res.latency_s,
            notes=res.notes,
        )
