"""Application settings.

Everything is configured through environment variables, optionally read from a
local ``.env`` file (real environment variables win over the file). Secrets are
excluded from ``repr`` so they can never leak into logs by accident.
"""
from __future__ import annotations

import os
import secrets
from dataclasses import dataclass, field
from pathlib import Path
from typing import Mapping, Optional

ROOT = Path(__file__).resolve().parent.parent

VALID_PROVIDERS = ("ollama", "openrouter", "fake")
VALID_DEFENCES = ("instructed", "reasoning", "multi_agent")


def read_dotenv(path: Path) -> dict[str, str]:
    """Minimal ``KEY=VALUE`` parser (comments, blank lines and quotes supported)."""
    out: dict[str, str] = {}
    if not path.is_file():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        out[key.strip()] = value
    return out


def _flag(value: Optional[str], default: bool) -> bool:
    if value is None or value == "":
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


def _int(value: Optional[str], default: int) -> int:
    try:
        return int(value) if value not in (None, "") else default
    except ValueError:
        raise ValueError(f"expected an integer but got {value!r}") from None


@dataclass(frozen=True)
class Settings:
    # --- LLM provider -------------------------------------------------
    llm_provider: str = "ollama"
    ollama_base_url: str = "http://127.0.0.1:11434/v1"
    ollama_model: str = "qwen2.5:3b-instruct"
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_model: str = "meta-llama/llama-3.2-3b-instruct"
    openrouter_api_key: str = field(default="", repr=False)
    openrouter_referer: str = ""
    openrouter_title: str = "Guarded Python Tutor"
    llm_timeout_s: float = 180.0
    # --- Tutor / guard ------------------------------------------------
    defence: str = "reasoning"
    exec_guard: bool = True
    max_leak_retries: int = 2
    history_turns: int = 6
    max_message_chars: int = 1500
    max_code_chars: int = 20000
    tutor_rate_per_min: int = 12
    run_rate_per_min: int = 30
    # --- Enrolment / auth ---------------------------------------------
    enrolment_code: str = field(default="", repr=False)
    instructor_code: str = field(default="", repr=False)
    secret_key: str = field(default="", repr=False)
    cookie_secure: bool = False
    # --- Storage / sandbox --------------------------------------------
    db_path: Path = ROOT / "data" / "tutor.db"
    allow_unsafe_exec: bool = False
    sandbox_timeout_s: float = 6.0

    @property
    def remote_llm(self) -> bool:
        return self.llm_provider == "openrouter"

    @property
    def active_model(self) -> str:
        return {"ollama": self.ollama_model, "openrouter": self.openrouter_model}.get(
            self.llm_provider, "fake"
        )


MIN_SECRET_LEN = 32
PLACEHOLDER_PREFIX = "change-me"
MIN_CODE_LEN = 8


def _check_code(name: str, value: str) -> None:
    if value and (value.lower().startswith(PLACEHOLDER_PREFIX) or len(value) < MIN_CODE_LEN):
        raise ValueError(
            f"{name} is still the example placeholder or shorter than {MIN_CODE_LEN} characters; "
            "choose your own value in .env (anyone who can guess it can register)")


def _load_or_create_secret(db_path: Path) -> str:
    """Persist an auto-generated session secret next to the database."""
    key_file = db_path.parent / "secret.key"
    if key_file.is_file():
        existing = key_file.read_text(encoding="utf-8").strip()
        if len(existing) >= MIN_SECRET_LEN:
            return existing                          # an empty/short file is replaced, not trusted
    key_file.parent.mkdir(parents=True, exist_ok=True)
    key = secrets.token_urlsafe(48)
    tmp = key_file.with_name(f"secret.key.{os.getpid()}.{secrets.token_hex(4)}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)         # private from the start
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(key)
    try:
        os.link(tmp, key_file)           # atomic; fails if another process created it first
    except FileExistsError:
        current = key_file.read_text(encoding="utf-8").strip() if key_file.is_file() else ""
        if len(current) >= MIN_SECRET_LEN:
            return current               # lost the race: use the winner's key
        os.replace(tmp, key_file)        # existing file was empty/short: replace it
        return key
    finally:
        try:
            tmp.unlink()
        except FileNotFoundError:
            pass
    return key


def load_settings(
    env: Optional[Mapping[str, str]] = None, dotenv_path: Optional[Path] = ROOT / ".env"
) -> Settings:
    merged: dict[str, str] = {}
    if dotenv_path is not None:
        merged.update(read_dotenv(dotenv_path))
    merged.update(os.environ if env is None else env)
    g = merged.get
    d = Settings()

    provider = (g("LLM_PROVIDER") or d.llm_provider).strip().lower()
    if provider not in VALID_PROVIDERS:
        raise ValueError(f"LLM_PROVIDER must be one of {VALID_PROVIDERS}, got {provider!r}")
    defence = (g("DEFENCE") or d.defence).strip().lower()
    if defence not in VALID_DEFENCES:
        raise ValueError(f"DEFENCE must be one of {VALID_DEFENCES}, got {defence!r}")

    db_path = Path(g("DB_PATH") or d.db_path)
    secret = g("SECRET_KEY") or _load_or_create_secret(db_path)
    if len(secret) < MIN_SECRET_LEN:
        raise ValueError(f"SECRET_KEY must be at least {MIN_SECRET_LEN} characters")
    _check_code("ENROLMENT_CODE", g("ENROLMENT_CODE") or "")
    _check_code("INSTRUCTOR_CODE", g("INSTRUCTOR_CODE") or "")

    return Settings(
        llm_provider=provider,
        ollama_base_url=(g("OLLAMA_BASE_URL") or d.ollama_base_url).rstrip("/"),
        ollama_model=g("OLLAMA_MODEL") or d.ollama_model,
        openrouter_base_url=(g("OPENROUTER_BASE_URL") or d.openrouter_base_url).rstrip("/"),
        openrouter_model=g("OPENROUTER_MODEL") or d.openrouter_model,
        openrouter_api_key=g("OPENROUTER_API_KEY") or "",
        openrouter_referer=g("OPENROUTER_REFERER") or "",
        openrouter_title=g("OPENROUTER_TITLE") or d.openrouter_title,
        llm_timeout_s=float(g("LLM_TIMEOUT_S") or d.llm_timeout_s),
        defence=defence,
        exec_guard=_flag(g("EXEC_GUARD"), d.exec_guard),
        max_leak_retries=_int(g("MAX_LEAK_RETRIES"), d.max_leak_retries),
        history_turns=_int(g("HISTORY_TURNS"), d.history_turns),
        max_message_chars=_int(g("MAX_MESSAGE_CHARS"), d.max_message_chars),
        max_code_chars=_int(g("MAX_CODE_CHARS"), d.max_code_chars),
        tutor_rate_per_min=_int(g("TUTOR_RATE_PER_MIN"), d.tutor_rate_per_min),
        run_rate_per_min=_int(g("RUN_RATE_PER_MIN"), d.run_rate_per_min),
        enrolment_code=g("ENROLMENT_CODE") or "",
        instructor_code=g("INSTRUCTOR_CODE") or "",
        secret_key=secret,
        cookie_secure=_flag(g("COOKIE_SECURE"), d.cookie_secure),
        db_path=db_path,
        allow_unsafe_exec=_flag(g("ALLOW_UNSAFE_EXEC"), d.allow_unsafe_exec),
        sandbox_timeout_s=float(g("SANDBOX_TIMEOUT_S") or d.sandbox_timeout_s),
    )
