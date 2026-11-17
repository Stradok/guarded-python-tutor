"""Enrolment, login, logout, profile and self-service data deletion."""
from __future__ import annotations

import hmac
import re
import sqlite3

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from ..context import AppContext, current_user, get_ctx
from ..db import utcnow
from ..security import DUMMY_HASH, hash_password, verify_password

router = APIRouter(prefix="/api", tags=["auth"])
USERNAME = re.compile(r"^[A-Za-z0-9_.-]{3,32}$")


class RegisterIn(BaseModel):
    username: str = Field(min_length=3, max_length=32)
    password: str = Field(min_length=8, max_length=128)
    enrolment_code: str = Field(min_length=1, max_length=128)
    consent: bool


class LoginIn(BaseModel):
    username: str = Field(max_length=64)
    password: str = Field(max_length=128)


class DeleteIn(BaseModel):
    password: str = Field(max_length=128)


def _client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def _role_for(code: str, ctx: AppContext) -> str:
    s = ctx.settings
    if not s.enrolment_code and not s.instructor_code:
        raise HTTPException(503, "registration is closed: no enrolment code has been configured")
    given = code.encode()
    if s.instructor_code and hmac.compare_digest(given, s.instructor_code.encode()):
        return "instructor"
    if s.enrolment_code and hmac.compare_digest(given, s.enrolment_code.encode()):
        return "student"
    raise HTTPException(403, "invalid enrolment code")


@router.post("/register", status_code=201)
def register(body: RegisterIn, request: Request, ctx: AppContext = Depends(get_ctx)):
    if not body.consent:
        raise HTTPException(422, "you must accept the privacy notice to enrol")
    if not USERNAME.fullmatch(body.username):
        raise HTTPException(422, "username must be 3-32 letters, digits, '.', '_' or '-'")
    ip = _client_ip(request)
    if not ctx.register_limiter.check(ip):             # stops guessing the enrolment codes
        raise HTTPException(429, "too many wrong enrolment codes; wait a few minutes")
    try:
        role = _role_for(body.enrolment_code, ctx)
    except HTTPException as exc:
        if exc.status_code == 403:
            ctx.register_limiter.record(ip)
        raise
    now = utcnow()
    pw_hash = hash_password(body.password)             # slow: done before taking the DB lock
    try:
        with ctx.db.tx(write=True) as conn:
            if conn.execute("SELECT 1 FROM users WHERE username = ?", (body.username,)).fetchone():
                raise HTTPException(409, "that username is taken")
            cur = conn.execute(
                "INSERT INTO users (username, pw_hash, role, consent_at, created_at) VALUES (?,?,?,?,?)",
                (body.username, pw_hash, role, now, now),
            )
            uid = cur.lastrowid
    except sqlite3.IntegrityError:
        raise HTTPException(409, "that username is taken") from None
    request.session.clear()
    request.session["uid"] = uid
    return {"username": body.username, "role": role}


@router.post("/login")
def login(body: LoginIn, request: Request, ctx: AppContext = Depends(get_ctx)):
    ip = _client_ip(request)
    key = f"{ip}|{body.username.lower()}"
    if not ctx.login_ip_limiter.check(ip) or not ctx.login_limiter.allow(key):
        raise HTTPException(429, "too many login attempts; wait a few minutes")
    with ctx.db.tx() as conn:
        row = conn.execute(
            "SELECT id, username, role, pw_hash FROM users WHERE username = ?", (body.username,)
        ).fetchone()
    ok = verify_password(body.password, row["pw_hash"] if row else DUMMY_HASH)
    if not row or not ok:
        ctx.login_ip_limiter.record(ip)                # spraying many usernames from one address
        raise HTTPException(401, "wrong username or password")
    ctx.login_limiter.reset(key)
    request.session.clear()
    request.session["uid"] = row["id"]
    return {"username": row["username"], "role": row["role"]}


@router.post("/logout")
def logout(request: Request):
    request.session.clear()
    return {"ok": True}


@router.get("/session")
def session(request: Request, ctx: AppContext = Depends(get_ctx)):
    """Who am I? Always 200, so the UI can check on first load without a 401."""
    uid = request.session.get("uid")
    if not uid:
        return {"user": None}
    with ctx.db.tx() as conn:
        row = conn.execute("SELECT username, role FROM users WHERE id = ?", (uid,)).fetchone()
    if row is None:
        request.session.clear()
        return {"user": None}
    return {"user": {"username": row["username"], "role": row["role"]}}


@router.get("/me")
def me(user: dict = Depends(current_user)):
    return {"username": user["username"], "role": user["role"]}


@router.delete("/me")
def delete_me(body: DeleteIn, request: Request, user: dict = Depends(current_user),
              ctx: AppContext = Depends(get_ctx)):
    """Right to erasure: removes the account and everything linked to it."""
    with ctx.db.tx(write=True) as conn:
        row = conn.execute("SELECT pw_hash FROM users WHERE id = ?", (user["id"],)).fetchone()
        if not row or not verify_password(body.password, row["pw_hash"]):
            raise HTTPException(403, "password incorrect")
        conn.execute("DELETE FROM users WHERE id = ?", (user["id"],))   # cascades
    ctx.db.purge_wal()
    request.session.clear()
    return {"deleted": True}
