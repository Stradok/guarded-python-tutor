"""Provider for any server that speaks the OpenAI ``/chat/completions`` API.

Ollama, OpenRouter, vLLM and llama.cpp all expose this API, so one class serves
them all; only the base URL, model name and (optional) API key differ.
"""
from __future__ import annotations

import time
from typing import Any, Optional, Sequence

import httpx

from .base import LLMError, LLMProvider, LLMResult, Message

RETRY_STATUS = {429, 500, 502, 503, 504}
MAX_RETRY_AFTER_S = 10.0


class _TransientBody(LLMError):
    """HTTP 200 whose body is an error object (OpenRouter does this for upstream failures)."""


def _retry_after(resp: httpx.Response) -> float:
    try:
        return min(max(float(resp.headers.get("retry-after", "")), 0.0), MAX_RETRY_AFTER_S)
    except ValueError:
        return 0.0


class OpenAICompatProvider(LLMProvider):
    def __init__(
        self,
        *,
        name: str,
        base_url: str,
        model: str,
        api_key: str = "",
        headers: Optional[dict[str, str]] = None,
        remote: bool = False,
        timeout: float = 120.0,
        retries: int = 1,
        backoff_s: float = 0.5,
        client: Optional[httpx.Client] = None,
    ) -> None:
        self.name = name
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.remote = remote
        self._api_key = api_key
        self._extra_headers = dict(headers or {})
        self._timeout = timeout
        self._retries = max(0, retries)
        self._backoff_s = backoff_s
        self._client = client or httpx.Client()

    # -- helpers ------------------------------------------------------
    def _headers(self) -> dict[str, str]:
        h = {"Content-Type": "application/json", **self._extra_headers}
        if self._api_key:
            h["Authorization"] = f"Bearer {self._api_key}"
        return h

    def _scrub(self, text: str) -> str:
        """Defence in depth: never let the API key appear in an error message."""
        if self._api_key:
            text = text.replace(self._api_key, "***")
        return text[:300]

    # -- API ----------------------------------------------------------
    def chat(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.4,
        max_tokens: int = 512,
    ) -> LLMResult:
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": list(messages),
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False,
        }
        url = f"{self.base_url}/chat/completions"
        start = time.monotonic()
        last_problem = "unknown error"
        wait = 0.0
        for attempt in range(self._retries + 1):
            wait = self._backoff_s * (2**attempt)
            try:
                resp = self._client.post(
                    url, json=payload, headers=self._headers(), timeout=self._timeout
                )
            except httpx.TimeoutException as exc:
                # not retried: a hung model would otherwise hold a server thread for
                # (retries + 1) x the timeout
                raise LLMError(f"{self.name}: no reply within {self._timeout:.0f}s") from exc
            except httpx.HTTPError as exc:
                last_problem = f"network error ({type(exc).__name__})"
            else:
                if resp.status_code in RETRY_STATUS and attempt < self._retries:
                    last_problem = f"HTTP {resp.status_code}"
                    wait = max(wait, _retry_after(resp))
                elif resp.status_code >= 400:
                    raise LLMError(
                        f"{self.name}: HTTP {resp.status_code}: {self._scrub(resp.text)}"
                    )
                else:
                    try:
                        return self._parse(resp, start)
                    except _TransientBody as exc:
                        if attempt >= self._retries:
                            raise
                        last_problem = str(exc)
            if attempt < self._retries:
                time.sleep(wait)
        raise LLMError(f"{self.name}: request failed after retries ({last_problem})")

    def _parse(self, resp: httpx.Response, start: float) -> LLMResult:
        try:
            data = resp.json()
        except ValueError as exc:
            raise LLMError(f"{self.name}: response was not JSON") from exc
        if isinstance(data, dict) and data.get("error"):
            raise _TransientBody(f"{self.name}: {self._scrub(str(data['error']))}")
        try:
            text = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise LLMError(f"{self.name}: unexpected response shape") from exc
        if not isinstance(text, str) or not text.strip():
            raise LLMError(f"{self.name}: model returned an empty reply")
        return LLMResult(
            text=text,
            model=str(data.get("model") or self.model),
            provider=self.name,
            latency_s=time.monotonic() - start,
            usage=data.get("usage") if isinstance(data.get("usage"), dict) else None,
        )

    def health(self) -> dict[str, Any]:
        try:
            resp = self._client.get(
                f"{self.base_url}/models", headers=self._headers(), timeout=5.0
            )
        except httpx.HTTPError as exc:
            return {"ok": False, "detail": f"unreachable ({type(exc).__name__})"}
        return {"ok": resp.status_code < 400, "detail": f"HTTP {resp.status_code}"}
