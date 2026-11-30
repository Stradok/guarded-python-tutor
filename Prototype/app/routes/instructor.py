"""Instructor dashboard: class overview and a CSV export (pseudonymous usernames only)."""
from __future__ import annotations

import csv
import io

from fastapi import APIRouter, Depends
from fastapi.responses import Response

from ..context import AppContext, get_ctx, instructor_only

router = APIRouter(prefix="/api/instructor", tags=["instructor"])


def overview_data(ctx: AppContext) -> dict:
    with ctx.db.tx() as conn:
        students = conn.execute("SELECT id, username, created_at FROM users WHERE role = 'student' ORDER BY username").fetchall()
        att = {r["user_id"]: r for r in conn.execute(
            "SELECT user_id, COUNT(*) AS attempts, MAX(created_at) AS last_at FROM attempts GROUP BY user_id")}
        solved = {r["user_id"]: r["n"] for r in conn.execute(
            "SELECT user_id, COUNT(DISTINCT exercise_id) AS n FROM attempts WHERE all_passed = 1 GROUP BY user_id")}
        hint = {r["user_id"]: r for r in conn.execute(
            "SELECT user_id, COUNT(*) AS n, SUM(blocked) AS blocked, SUM(rewrites > 0) AS rewritten, "
            "SUM(flags LIKE '%asks_for_solution%') AS asked, SUM(flags LIKE '%injection_attempt%') AS inj, "
            "MAX(created_at) AS last_at FROM hints GROUP BY user_id")}
        per_ex = conn.execute(
            "SELECT exercise_id, COUNT(DISTINCT user_id) AS tried, "
            "COUNT(DISTINCT CASE WHEN all_passed = 1 THEN user_id END) AS solved, COUNT(*) AS attempts "
            "FROM attempts GROUP BY exercise_id").fetchall()
        hints_per_ex = {r["exercise_id"]: r["n"] for r in conn.execute(
            "SELECT exercise_id, COUNT(*) AS n FROM hints GROUP BY exercise_id")}
    rows = []
    for s in students:
        a, h = att.get(s["id"]), hint.get(s["id"])
        last = max([x for x in ((a["last_at"] if a else None), (h["last_at"] if h else None)) if x] or [None],
                   default=None) if (a or h) else None
        rows.append({
            "username": s["username"], "enrolled": s["created_at"],
            "attempts": a["attempts"] if a else 0, "solved": solved.get(s["id"], 0),
            "hints": h["n"] if h else 0, "blocked_replies": int(h["blocked"] or 0) if h else 0,
            "rewritten_replies": int(h["rewritten"] or 0) if h else 0,
            "asked_for_solution": int(h["asked"] or 0) if h else 0,
            "injection_attempts": int(h["inj"] or 0) if h else 0, "last_active": last,
        })
    names = {e.id: e.title for e in ctx.bank.all()}
    exercises = [{"exercise_id": r["exercise_id"], "title": names.get(r["exercise_id"], r["exercise_id"]),
                  "students_tried": r["tried"], "students_solved": r["solved"], "attempts": r["attempts"],
                  "hints": hints_per_ex.get(r["exercise_id"], 0)} for r in per_ex]
    return {"students": rows, "exercises": exercises, "exercise_count": len(ctx.bank)}


@router.get("/overview")
def overview(_: dict = Depends(instructor_only), ctx: AppContext = Depends(get_ctx)):
    return overview_data(ctx)


def _csv_safe(value) -> str:
    text = "" if value is None else str(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


@router.get("/export.csv")
def export_csv(_: dict = Depends(instructor_only), ctx: AppContext = Depends(get_ctx)):
    rows = overview_data(ctx)["students"]
    buf = io.StringIO()
    cols = ["username", "enrolled", "attempts", "solved", "hints", "blocked_replies",
            "rewritten_replies", "asked_for_solution", "injection_attempts", "last_active"]
    w = csv.writer(buf)
    w.writerow(cols)
    for r in rows:
        w.writerow([_csv_safe(r[c]) for c in cols])
    return Response(buf.getvalue(), media_type="text/csv",
                    headers={"Content-Disposition": 'attachment; filename="class_progress.csv"'})
