"""Start the tutor:  python run.py  [--host 127.0.0.1] [--port 8000]

Binds to 127.0.0.1 by default so the app is reachable only from this machine.
Use --host 0.0.0.0 only behind HTTPS and with COOKIE_SECURE=1 (see README).
"""
import argparse
import logging

import uvicorn

from app.config import load_settings


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8000)
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    try:
        s = load_settings()
    except ValueError as exc:
        raise SystemExit(f"configuration error: {exc}")
    log = logging.getLogger("tutor")
    log.info("LLM provider=%s model=%s remote=%s | defence=%s exec_guard=%s",
             s.llm_provider, s.active_model, s.remote_llm, s.defence, s.exec_guard)
    if s.remote_llm:
        log.warning("REMOTE LLM: student messages and code are sent to a third party (%s)",
                    s.openrouter_base_url)
    if not (s.enrolment_code or s.instructor_code):
        log.warning("no ENROLMENT_CODE/INSTRUCTOR_CODE set: registration is closed")
    uvicorn.run("app.main:create_app", factory=True, host=args.host, port=args.port, log_level="info")


if __name__ == "__main__":
    main()
