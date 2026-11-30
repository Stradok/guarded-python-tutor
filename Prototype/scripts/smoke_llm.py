"""Check the configured model end to end:  python scripts/smoke_llm.py

Reads the same settings as the app (.env / environment), so it tests exactly
what the server will use, whether that is Ollama or OpenRouter.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import load_settings          # noqa: E402
from app.llm.base import LLMError             # noqa: E402
from app.llm.factory import build_provider    # noqa: E402


def main() -> int:
    s = load_settings()
    print(f"provider={s.llm_provider} model={s.active_model} remote={s.remote_llm}")
    llm = build_provider(s)
    print("health:", llm.health())
    try:
        r = llm.chat(
            [
                {"role": "system", "content": "You are a concise Python tutor."},
                {"role": "user", "content": "In one sentence, what is a list comprehension?"},
            ],
            max_tokens=80,
        )
    except LLMError as exc:
        print("FAILED:", exc)
        return 1
    print(f"reply ({r.latency_s:.1f}s, model {r.model}): {r.text.strip()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
