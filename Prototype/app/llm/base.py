"""The one interface the rest of the app uses to talk to a language model.

Nothing outside ``app/llm`` knows which backend is in use. To add another
backend, subclass :class:`LLMProvider` and register it in ``factory.py``.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Optional, Sequence

Message = dict  # {"role": "system" | "user" | "assistant", "content": str}


class LLMError(RuntimeError):
    """Any failure talking to the model. Messages never contain credentials."""


class LLMConfigError(LLMError):
    """The provider is selected but not configured (e.g. missing API key)."""


@dataclass(frozen=True)
class LLMResult:
    text: str
    model: str
    provider: str
    latency_s: float
    usage: Optional[dict[str, Any]] = None


class LLMProvider(ABC):
    name: str = "base"
    model: str = ""
    #: True when prompts leave this machine (shown to users and instructors).
    remote: bool = False

    @abstractmethod
    def chat(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.4,
        max_tokens: int = 512,
    ) -> LLMResult:
        """Return the assistant reply for ``messages``."""

    def health(self) -> dict[str, Any]:
        """Cheap reachability check used by ``/api/health``."""
        return {"ok": True, "detail": "no health check implemented"}
