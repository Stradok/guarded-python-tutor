"""Shared application objects, created once in ``create_app`` and reached from
routes through ``request.app.state.ctx``."""
from __future__ import annotations

from dataclasses import dataclass

from fastapi import Depends, HTTPException, Request

from .config import Settings
from .db import Database
from .exercises import ExerciseBank
from .llm.base import LLMProvider
from .security import RateLimiter
from .tutor.service import TutorService


@dataclass
class AppContext:
    settings: Settings
    db: Database
    bank: ExerciseBank
    llm: LLMProvider
    tutor: TutorService
    tutor_limiter: RateLimiter
    login_limiter: RateLimiter        # failed logins per ip+username
    login_ip_limiter: RateLimiter     # failed logins per ip, any username
    register_limiter: RateLimiter     # wrong enrolment codes per ip
    run_limiter: RateLimiter          # sandbox runs/submissions per user


def get_ctx(request: Request) -> AppContext:
    return request.app.state.ctx


def current_user(request: Request, ctx: AppContext = Depends(get_ctx)) -> dict:
    uid = request.session.get("uid")
    if not uid:
        raise HTTPException(401, "please log in")
    with ctx.db.tx() as conn:
        row = conn.execute("SELECT id, username, role FROM users WHERE id = ?", (uid,)).fetchone()
    if row is None:
        request.session.clear()
        raise HTTPException(401, "please log in")
    return dict(row)


def instructor_only(user: dict = Depends(current_user)) -> dict:
    if user["role"] != "instructor":
        raise HTTPException(403, "instructors only")
    return user
