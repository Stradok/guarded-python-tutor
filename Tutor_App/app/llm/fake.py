"""A scripted provider for tests and for running the app with no model at all."""
from __future__ import annotations

import time
from typing import Callable, Optional, Sequence, Union

from .base import LLMError, LLMProvider, LLMResult, Message

Script = Union[Sequence[str], Callable[[Sequence[Message]], str]]

DEFAULT_REPLY = (
    "Let's break the problem down. What should your function return for the "
    "simplest possible input? Try that case by hand first."
)


class FakeProvider(LLMProvider):
    name = "fake"
    remote = False

    def __init__(self, script: Optional[Script] = None, model: str = "fake-model") -> None:
        self.model = model
        self._script = script
        self._index = 0
        self.calls: list[list[Message]] = []

    def chat(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.4,
        max_tokens: int = 512,
    ) -> LLMResult:
        self.calls.append([dict(m) for m in messages])
        start = time.monotonic()
        if self._script is None:
            text = DEFAULT_REPLY
        elif callable(self._script):
            text = self._script(messages)
        else:
            if self._index >= len(self._script):
                raise LLMError("fake: script exhausted")
            text = self._script[self._index]
            self._index += 1
        return LLMResult(text=text, model=self.model, provider=self.name,
                         latency_s=time.monotonic() - start)
