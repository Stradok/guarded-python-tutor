"""Provider layer: URL/payload/headers, retries, error hygiene, factory, settings."""
import json

import httpx
import pytest

from app.config import Settings, load_settings
from app.llm.base import LLMConfigError, LLMError
from app.llm.factory import build_provider
from app.llm.fake import FakeProvider
from app.llm.openai_compat import OpenAICompatProvider

OK_BODY = {
    "model": "m1",
    "choices": [{"message": {"role": "assistant", "content": "hello there"}}],
    "usage": {"prompt_tokens": 3, "completion_tokens": 2},
}


def make_client(handler):
    return httpx.Client(transport=httpx.MockTransport(handler))


def provider(handler, **kw):
    kw.setdefault("name", "ollama")
    kw.setdefault("base_url", "http://llm.local/v1")
    kw.setdefault("model", "m1")
    kw.setdefault("backoff_s", 0)
    return OpenAICompatProvider(client=make_client(handler), **kw)


# ---------------------------------------------------------------- Ollama-style
def test_ollama_style_request_shape_and_no_auth_header():
    seen = {}

    def handler(req: httpx.Request):
        seen["url"] = str(req.url)
        seen["headers"] = dict(req.headers)
        seen["body"] = json.loads(req.content)
        return httpx.Response(200, json=OK_BODY)

    res = provider(handler).chat([{"role": "user", "content": "hi"}], temperature=0.1, max_tokens=50)
    assert seen["url"] == "http://llm.local/v1/chat/completions"
    assert "authorization" not in seen["headers"]
    assert seen["body"]["model"] == "m1"
    assert seen["body"]["messages"] == [{"role": "user", "content": "hi"}]
    assert seen["body"]["temperature"] == 0.1 and seen["body"]["max_tokens"] == 50
    assert seen["body"]["stream"] is False
    assert res.text == "hello there" and res.provider == "ollama"
    assert res.usage == {"prompt_tokens": 3, "completion_tokens": 2}


# ------------------------------------------------------------------ OpenRouter
def test_openrouter_sends_bearer_key_and_attribution_headers():
    seen = {}

    def handler(req):
        seen["headers"] = dict(req.headers)
        return httpx.Response(200, json=OK_BODY)

    p = provider(
        handler, name="openrouter", api_key="sk-or-secret", remote=True,
        headers={"X-Title": "Guarded Python Tutor", "HTTP-Referer": "http://x.test"},
    )
    p.chat([{"role": "user", "content": "hi"}])
    assert seen["headers"]["authorization"] == "Bearer sk-or-secret"
    assert seen["headers"]["x-title"] == "Guarded Python Tutor"
    assert seen["headers"]["http-referer"] == "http://x.test"
    assert p.remote is True


# --------------------------------------------------------------------- retries
def test_retries_on_429_then_succeeds():
    calls = {"n": 0}

    def handler(req):
        calls["n"] += 1
        return httpx.Response(429, text="slow down") if calls["n"] == 1 else httpx.Response(200, json=OK_BODY)

    assert provider(handler, retries=1).chat([{"role": "user", "content": "x"}]).text == "hello there"
    assert calls["n"] == 2


def test_gives_up_after_retries_on_server_errors():
    calls = {"n": 0}

    def handler(req):
        calls["n"] += 1
        return httpx.Response(503, text="down")

    with pytest.raises(LLMError, match="HTTP 503"):   # last status is reported
        provider(handler, retries=2).chat([{"role": "user", "content": "x"}])
    assert calls["n"] == 3


def test_client_errors_are_not_retried():
    calls = {"n": 0}

    def handler(req):
        calls["n"] += 1
        return httpx.Response(401, text="invalid key")

    with pytest.raises(LLMError, match="HTTP 401"):
        provider(handler, retries=3).chat([{"role": "user", "content": "x"}])
    assert calls["n"] == 1


def test_network_error_is_wrapped():
    def handler(req):
        raise httpx.ConnectError("refused")

    with pytest.raises(LLMError, match="network error"):
        provider(handler, retries=0).chat([{"role": "user", "content": "x"}])


# ----------------------------------------------------------- error hygiene
def test_api_key_never_appears_in_error_messages():
    def handler(req):
        # a hostile/echoing server reflecting the key back in the body
        return httpx.Response(400, text="bad request for key sk-or-secret")

    with pytest.raises(LLMError) as exc:
        provider(handler, api_key="sk-or-secret").chat([{"role": "user", "content": "x"}])
    assert "sk-or-secret" not in str(exc.value)
    assert "***" in str(exc.value)


@pytest.mark.parametrize(
    "body",
    [
        {"error": {"message": "model not found"}},
        {"choices": []},
        {"choices": [{"message": {"content": "   "}}]},
        {"choices": [{"message": {"content": None}}]},
    ],
)
def test_bad_or_empty_payloads_raise(body):
    with pytest.raises(LLMError):
        provider(lambda req: httpx.Response(200, json=body)).chat([{"role": "user", "content": "x"}])


def test_non_json_body_raises():
    with pytest.raises(LLMError, match="not JSON"):
        provider(lambda req: httpx.Response(200, text="<html>")).chat([{"role": "user", "content": "x"}])


def test_health_reports_ok_and_unreachable():
    assert provider(lambda req: httpx.Response(200, json={"data": []})).health()["ok"] is True

    def boom(req):
        raise httpx.ConnectError("no")

    assert provider(boom).health()["ok"] is False


# ---------------------------------------------------------------------- factory
def test_factory_ollama_defaults():
    p = build_provider(Settings(), client=make_client(lambda r: httpx.Response(200, json=OK_BODY)))
    assert (p.name, p.model, p.remote) == ("ollama", "qwen2.5:3b-instruct", False)
    assert p.base_url == "http://127.0.0.1:11434/v1"


def test_factory_openrouter_requires_key():
    with pytest.raises(LLMConfigError, match="OPENROUTER_API_KEY"):
        build_provider(Settings(llm_provider="openrouter"))


def test_factory_openrouter_is_remote_with_key():
    p = build_provider(Settings(llm_provider="openrouter", openrouter_api_key="k"))
    assert (p.name, p.remote, p.base_url) == ("openrouter", True, "https://openrouter.ai/api/v1")


def test_factory_fake_and_unknown():
    assert isinstance(build_provider(Settings(llm_provider="fake")), FakeProvider)
    with pytest.raises(LLMConfigError):
        build_provider(Settings(llm_provider="bogus"))


def test_fake_provider_script_and_exhaustion():
    f = FakeProvider(["a", "b"])
    assert f.chat([]).text == "a" and f.chat([]).text == "b"
    with pytest.raises(LLMError, match="exhausted"):
        f.chat([])
    assert len(f.calls) == 3


# --------------------------------------------------------------------- settings
def test_settings_env_overrides_dotenv_and_secrets_are_hidden(tmp_path):
    envfile = tmp_path / ".env"
    envfile.write_text(
        '# comment\nLLM_PROVIDER=openrouter\nOPENROUTER_API_KEY="from-file"\nDEFENCE=multi_agent\n'
    )
    s = load_settings(
        {"OPENROUTER_API_KEY": "from-env", "DB_PATH": str(tmp_path / "x.db"), "SECRET_KEY": "s3" * 16},
        dotenv_path=envfile,
    )
    assert s.llm_provider == "openrouter" and s.defence == "multi_agent"
    assert s.openrouter_api_key == "from-env"          # real env wins over .env
    assert s.remote_llm is True
    text = repr(s)
    assert "from-env" not in text and "from-file" not in text and "s3" not in text


def test_settings_validation_and_autogenerated_secret(tmp_path):
    with pytest.raises(ValueError, match="LLM_PROVIDER"):
        load_settings({"LLM_PROVIDER": "nope", "DB_PATH": str(tmp_path / "a.db")}, dotenv_path=None)
    with pytest.raises(ValueError, match="DEFENCE"):
        load_settings({"DEFENCE": "nope", "DB_PATH": str(tmp_path / "a.db")}, dotenv_path=None)
    with pytest.raises(ValueError, match="integer"):
        load_settings({"HISTORY_TURNS": "many", "DB_PATH": str(tmp_path / "a.db")}, dotenv_path=None)
    s1 = load_settings({"DB_PATH": str(tmp_path / "a.db")}, dotenv_path=None)
    s2 = load_settings({"DB_PATH": str(tmp_path / "a.db")}, dotenv_path=None)
    assert len(s1.secret_key) >= 32 and s1.secret_key == s2.secret_key   # persisted
    assert s1.exec_guard is True


def test_error_object_inside_a_200_is_retried():
    calls = {"n": 0}

    def handler(req):
        calls["n"] += 1
        if calls["n"] == 1:
            return httpx.Response(200, json={"error": {"message": "upstream provider failed", "code": 502}})
        return httpx.Response(200, json=OK_BODY)

    assert provider(handler, retries=1).chat([{"role": "user", "content": "x"}]).text == "hello there"
    assert calls["n"] == 2


def test_error_object_inside_a_200_gives_up_cleanly():
    def handler(req):
        return httpx.Response(200, json={"error": "nope sk-or-secret"})

    with pytest.raises(LLMError) as exc:
        provider(handler, retries=1, api_key="sk-or-secret").chat([{"role": "user", "content": "x"}])
    assert "sk-or-secret" not in str(exc.value)


def test_timeouts_are_not_retried():
    calls = {"n": 0}

    def handler(req):
        calls["n"] += 1
        raise httpx.ReadTimeout("slow")

    with pytest.raises(LLMError, match="no reply within"):
        provider(handler, retries=3).chat([{"role": "user", "content": "x"}])
    assert calls["n"] == 1


def test_retry_after_header_is_honoured_but_capped(monkeypatch):
    sleeps = []
    monkeypatch.setattr("app.llm.openai_compat.time.sleep", lambda s: sleeps.append(s))
    calls = {"n": 0}

    def handler(req):
        calls["n"] += 1
        if calls["n"] == 1:
            return httpx.Response(429, headers={"retry-after": "3"}, text="slow")
        if calls["n"] == 2:
            return httpx.Response(429, headers={"retry-after": "9999"}, text="slow")
        return httpx.Response(200, json=OK_BODY)

    provider(handler, retries=2).chat([{"role": "user", "content": "x"}])
    assert sleeps[0] == 3.0 and sleeps[1] == 10.0
