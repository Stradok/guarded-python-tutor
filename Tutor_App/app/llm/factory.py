"""Choose the model backend from settings. This is the only place that knows
which concrete providers exist."""
from __future__ import annotations

from typing import Optional

import httpx

from ..config import Settings
from .base import LLMConfigError, LLMProvider
from .fake import FakeProvider
from .openai_compat import OpenAICompatProvider


def build_provider(s: Settings, *, client: Optional[httpx.Client] = None) -> LLMProvider:
    if s.llm_provider == "ollama":
        return OpenAICompatProvider(
            name="ollama",
            base_url=s.ollama_base_url,
            model=s.ollama_model,
            remote=False,
            timeout=s.llm_timeout_s,
            client=client,
        )
    if s.llm_provider == "openrouter":
        if not s.openrouter_api_key:
            raise LLMConfigError(
                "LLM_PROVIDER=openrouter but OPENROUTER_API_KEY is not set"
            )
        headers = {"X-Title": s.openrouter_title}
        if s.openrouter_referer:
            headers["HTTP-Referer"] = s.openrouter_referer
        return OpenAICompatProvider(
            name="openrouter",
            base_url=s.openrouter_base_url,
            model=s.openrouter_model,
            api_key=s.openrouter_api_key,
            headers=headers,
            remote=True,  # prompts leave this machine
            timeout=s.llm_timeout_s,
            client=client,
        )
    if s.llm_provider == "fake":
        return FakeProvider()
    raise LLMConfigError(f"unknown LLM provider {s.llm_provider!r}")
