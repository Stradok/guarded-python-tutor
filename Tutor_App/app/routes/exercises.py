"""Exercises, running/submitting code, the tutor, and the student's progress."""
from __future__ import annotations

import logging
from collections import defaultdict

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from ..context import AppContext, current_user, get_ctx
from ..db import utcnow
from ..grading import grade, run_code
from ..llm.base import LLMError
from ..sandbox import SandboxUnavailable
from ..tutor.input_guard import sanitise

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["exercises"])

SANDBOX_DOWN = "Code can't be run right now: the safe execution environment is unavailable."
TUTOR_DOWN = "The tutor is unavailable right now. Please try again in a moment."


class CodeIn(BaseModel):
    code: str = Field(max_length=100_000)
    stdin: str = Field(default="", max_length=5_000)


class HintIn(BaseModel):
    message: str = Field(max_length=10_000)
    code: str = Field(default="", max_length=100_000)


def _exercise(ctx: AppContext, exercise_id: str):
    ex = ctx.bank.get(exercise_id)
    if ex is None:
        raise HTTPException(404, "no such exercise")
    return ex


def _check_code(ctx: AppContext, code: str) -> str:
    if len(code) > ctx.settings.max_code_chars:
        raise HTTPException(413, f"code is too long (max {ctx.settings.max_code_chars} characters)")
    return code


def _throttle_runs(ctx: AppContext, user: dict) -> None:
    """Each run starts a sandbox for up to several seconds; cap how fast one user can."""
    if not ctx.run_limiter.allow(str(user["id"])):
        raise HTTPException(429, "you're running code very quickly; wait a moment and try again")


@router.get("/exercises")
def list_exercises(user: dict = Depends(current_user), ctx: AppContext = Depends(get_ctx)):
    with ctx.db.tx() as conn:
        solved = {r["exercise_id"] for r in conn.execute(
            "SELECT DISTINCT exercise_id FROM attempts WHERE user_id = ? AND all_passed = 1", (user["id"],))}
    return [{**e.summary(), "solved": e.id in solved} for e in ctx.bank.all()]


@router.get("/exercises/{exercise_id}")
def get_exercise(exercise_id: str, user: dict = Depends(current_user), ctx: AppContext = Depends(get_ctx)):
    return _exercise(ctx, exercise_id).public()


@router.post("/exercises/{exercise_id}/run")
def run(exercise_id: str, body: CodeIn, user: dict = Depends(current_user),
        ctx: AppContext = Depends(get_ctx)):
    _exercise(ctx, exercise_id)
    _check_code(ctx, body.code)
    _throttle_runs(ctx, user)
    try:
        return run_code(body.code, body.stdin, ctx.settings)
    except SandboxUnavailable:
        raise HTTPException(503, SANDBOX_DOWN)


@router.post("/exercises/{exercise_id}/submit")
def submit(exercise_id: str, body: CodeIn, user: dict = Depends(current_user),
           ctx: AppContext = Depends(get_ctx)):
    ex = _exercise(ctx, exercise_id)
    _check_code(ctx, body.code)
    _throttle_runs(ctx, user)
    try:
        result = grade(ex, body.code, ctx.settings)
    except SandboxUnavailable:
        raise HTTPException(503, SANDBOX_DOWN)
    with ctx.db.tx() as conn:
        conn.execute(
            "INSERT INTO attempts (user_id, exercise_id, code, passed, total, all_passed, error, created_at)"
            " VALUES (?,?,?,?,?,?,?,?)",
            (user["id"], ex.id, body.code, result.passed, result.total, int(result.all_passed),
             result.error, utcnow()),
        )
    return result.public()


@router.post("/exercises/{exercise_id}/hint")
def hint(exercise_id: str, body: HintIn, user: dict = Depends(current_user),
         ctx: AppContext = Depends(get_ctx)):
    ex = _exercise(ctx, exercise_id)
    _check_code(ctx, body.code)
    if not sanitise(body.message, ctx.settings.max_message_chars).text:
        raise HTTPException(422, "please write a question for the tutor")
    if not ctx.tutor_limiter.allow(str(user["id"])):
        raise HTTPException(429, "you're asking very quickly; wait a moment and try again")

    try:
        summary = grade(ex, body.code, ctx.settings).tutor_summary() if body.code.strip() \
            else "The student has not written any code yet."
    except SandboxUnavailable:
        summary = "Test results are unavailable."
    with ctx.db.tx() as conn:
        rows = conn.execute(
            "SELECT user_message, reply FROM hints WHERE user_id = ? AND exercise_id = ? "
            "ORDER BY id DESC LIMIT ?", (user["id"], ex.id, ctx.settings.history_turns)).fetchall()
    history: list[dict] = []
    for r in reversed(rows):
        history += [{"role": "user", "content": r["user_message"]},
                    {"role": "assistant", "content": r["reply"]}]
    try:
        out = ctx.tutor.respond(ex, body.code, summary, history, body.message)
    except LLMError as exc:
        log.warning("tutor LLM failure: %s", exc)      # details stay in the server log
        raise HTTPException(503, TUTOR_DOWN)
    with ctx.db.tx() as conn:
        conn.execute(
            "INSERT INTO hints (user_id, exercise_id, user_message, reply, defence, flags, llm_calls,"
            " rewrites, blocked, provider, model, latency_s, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (user["id"], ex.id, sanitise(body.message, ctx.settings.max_message_chars).text, out.reply,
             out.defence, ",".join(out.flags), out.llm_calls, out.rewrites, int(out.blocked),
             out.provider, out.model, out.latency_s, utcnow()),
        )
    return {
        "reply": out.reply, "defence": out.defence, "blocked": out.blocked,
        "rewritten": out.rewrites > 0, "flags": list(out.flags),
        "model": out.model, "provider": out.provider, "remote": ctx.llm.remote,
        "latency_s": round(out.latency_s, 2),
    }


@router.get("/exercises/{exercise_id}/history")
def history(exercise_id: str, user: dict = Depends(current_user), ctx: AppContext = Depends(get_ctx)):
    ex = _exercise(ctx, exercise_id)
    with ctx.db.tx() as conn:
        rows = conn.execute(
            "SELECT user_message, reply, blocked, rewrites, created_at FROM hints "
            "WHERE user_id = ? AND exercise_id = ? ORDER BY id", (user["id"], ex.id)).fetchall()
        last = conn.execute(
            "SELECT code FROM attempts WHERE user_id = ? AND exercise_id = ? ORDER BY id DESC LIMIT 1",
            (user["id"], ex.id)).fetchone()
    return {
        "messages": [{"user": r["user_message"], "reply": r["reply"], "blocked": bool(r["blocked"]),
                      "rewritten": r["rewrites"] > 0, "at": r["created_at"]} for r in rows],
        "last_submitted_code": last["code"] if last else None,
    }


@router.get("/progress")
def progress(user: dict = Depends(current_user), ctx: AppContext = Depends(get_ctx)):
    with ctx.db.tx() as conn:
        att = conn.execute(
            "SELECT exercise_id, COUNT(*) AS attempts, MAX(all_passed) AS solved, MAX(passed) AS best, "
            "MAX(total) AS total FROM attempts WHERE user_id = ? GROUP BY exercise_id", (user["id"],)).fetchall()
        hints = {r["exercise_id"]: r["n"] for r in conn.execute(
            "SELECT exercise_id, COUNT(*) AS n FROM hints WHERE user_id = ? GROUP BY exercise_id", (user["id"],))}
    by_ex = {r["exercise_id"]: r for r in att}
    exercises, concepts = [], defaultdict(lambda: {"solved": 0, "total": 0})
    for e in ctx.bank.all():
        r = by_ex.get(e.id)
        solved = bool(r and r["solved"])
        concepts[e.concept]["total"] += 1
        concepts[e.concept]["solved"] += int(solved)
        exercises.append({
            **e.summary(), "attempts": r["attempts"] if r else 0, "solved": solved,
            "best_passed": r["best"] if r else 0, "total_cases": len(e.cases),
            "hints": hints.get(e.id, 0),
        })
    n_solved = sum(1 for x in exercises if x["solved"])
    return {"solved": n_solved, "total": len(exercises), "hints": sum(hints.values()),
            "exercises": exercises, "concepts": dict(concepts)}
