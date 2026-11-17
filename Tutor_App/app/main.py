"""Application factory.  Run:  python run.py   (or: uvicorn --factory app.main:create_app)"""
from __future__ import annotations

import time
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from .config import Settings, load_settings
from .context import AppContext
from .db import Database
from .exercises import ExerciseBank
from .llm.base import LLMProvider
from .llm.factory import build_provider
from .routes import auth, exercises, instructor
from .sandbox import sandbox_mode
from .security import RateLimiter
from .tutor.service import TutorService

STATIC = Path(__file__).resolve().parent.parent / "static"
UNSAFE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}
CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
       "connect-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'")


def create_app(
    settings: Optional[Settings] = None,
    llm: Optional[LLMProvider] = None,
    bank: Optional[ExerciseBank] = None,
) -> FastAPI:
    settings = settings or load_settings()
    llm = llm or build_provider(settings)
    bank = bank or ExerciseBank()
    ctx = AppContext(
        settings=settings, db=Database(settings.db_path), bank=bank, llm=llm,
        tutor=TutorService(llm, settings),
        tutor_limiter=RateLimiter(settings.tutor_rate_per_min, 60.0),
        login_limiter=RateLimiter(10, 300.0),
        login_ip_limiter=RateLimiter(30, 600.0),
        register_limiter=RateLimiter(10, 600.0),
        run_limiter=RateLimiter(settings.run_rate_per_min, 60.0),
    )
    app = FastAPI(title="Guarded Python Tutor", docs_url=None, redoc_url=None, openapi_url=None)
    app.state.ctx = ctx

    @app.middleware("http")
    async def security_layer(request: Request, call_next):
        # CSRF: a browser POST from another site carries a foreign Origin; refuse it.
        if request.method in UNSAFE_METHODS:
            origin = request.headers.get("origin")
            if origin and urlparse(origin).netloc != request.headers.get("host", ""):
                return JSONResponse({"detail": "cross-site request refused"}, status_code=403)
        response = await call_next(request)
        response.headers["Content-Security-Policy"] = CSP
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-Frame-Options"] = "DENY"
        if request.url.path.startswith("/api"):
            response.headers["Cache-Control"] = "no-store"
        return response

    app.add_middleware(
        SessionMiddleware, secret_key=settings.secret_key, session_cookie="tutor_session",
        max_age=7 * 24 * 3600, same_site="lax", https_only=settings.cookie_secure,
    )

    @app.get("/api/config")
    def public_config():
        """Everything the UI needs before login. No secrets."""
        return {
            "provider": llm.name, "model": llm.model, "remote": llm.remote,
            "defence": settings.defence, "exec_guard": settings.exec_guard,
            "registration_open": bool(settings.enrolment_code or settings.instructor_code),
        }

    health_cache: dict = {"at": 0.0, "h": None}

    @app.get("/api/health")
    def health():
        # unauthenticated, so cache the provider probe: no free outbound requests (or key use)
        if time.monotonic() - health_cache["at"] > 10 or health_cache["h"] is None:
            health_cache.update(at=time.monotonic(), h=llm.health())
        h = health_cache["h"]
        mode = sandbox_mode(settings.allow_unsafe_exec)
        return {
            "status": "ok" if h["ok"] and mode == "bwrap" else "degraded",
            "llm": {"provider": llm.name, "model": llm.model, "remote": llm.remote, **h},
            "sandbox": mode,
            "defence": settings.defence, "exec_guard": settings.exec_guard,
            "exercises": len(bank),
        }

    app.include_router(auth.router)
    app.include_router(exercises.router)
    app.include_router(instructor.router)

    @app.get("/", include_in_schema=False)
    def index():
        page = STATIC / "index.html"
        if not page.is_file():
            return JSONResponse({"detail": "frontend not installed"}, status_code=404)
        return FileResponse(page)

    if STATIC.is_dir():
        app.mount("/static", StaticFiles(directory=STATIC), name="static")
    return app
