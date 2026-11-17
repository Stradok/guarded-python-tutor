"""HTTP API end to end with a scripted fake model and the real sandbox."""
import time

import pytest
from fastapi.testclient import TestClient

from app.exercises import ExerciseBank
from app.llm.base import LLMError
from app.sandbox import sandbox_mode
from tests.conftest import HINT, new_client, register

BANK = ExerciseBank()
REF = BANK.get("sum_even").reference
needs_sandbox = pytest.mark.skipif(sandbox_mode() != "bwrap", reason="needs bubblewrap")


# ------------------------------------------------------------------ enrolment
def test_registration_closed_without_codes(make_app, tmp_path):
    from app.config import Settings
    from app.llm.fake import FakeProvider
    from app.main import create_app
    app = create_app(Settings(llm_provider="fake", db_path=tmp_path / "c.db", secret_key="k" * 24),
                     llm=FakeProvider())
    with TestClient(app) as c:
        assert c.get("/api/config").json()["registration_open"] is False
        r = register(c)
        assert r.status_code == 503


def test_register_validation_and_roles(client):
    assert register(client, role_code="wrong").status_code == 403
    assert client.post("/api/register", json={"username": "bob", "password": "longenough1",
                       "enrolment_code": "class-code", "consent": False}).status_code == 422
    assert register(client, password="short").status_code == 422
    assert register(client, username="bad name!").status_code == 422
    ok = register(client, "alice")
    assert ok.status_code == 201 and ok.json() == {"username": "alice", "role": "student"}
    assert register(new_client(client.app_), "ALICE").status_code == 409          # case-insensitive
    t = register(new_client(client.app_), "prof", role_code="teacher-code")
    assert t.json()["role"] == "instructor"


def test_login_logout_session_cookie_and_auth_required(client):
    assert client.get("/api/me").status_code == 401
    register(client)
    cookie = client.cookies.jar
    assert client.get("/api/me").json() == {"username": "alice", "role": "student"}
    client.post("/api/logout")
    assert client.get("/api/me").status_code == 401
    bad = client.post("/api/login", json={"username": "alice", "password": "nope-nope-1"})
    assert bad.status_code == 401
    assert client.post("/api/login", json={"username": "nobody", "password": "nope-nope-1"}).status_code == 401
    good = client.post("/api/login", json={"username": "alice", "password": "correct-horse-1"})
    assert good.status_code == 200
    set_cookie = good.headers["set-cookie"].lower()
    assert "httponly" in set_cookie and "samesite=lax" in set_cookie


def test_login_is_throttled(client):
    register(client)
    client.post("/api/logout")
    codes = [client.post("/api/login", json={"username": "alice", "password": "x" * 9}).status_code
             for _ in range(12)]
    assert codes[:10] == [401] * 10 and codes[10:] == [429, 429]


def test_cross_site_post_is_refused(client):
    r = client.post("/api/register", headers={"Origin": "https://evil.example"},
                    json={"username": "eve", "password": "longenough1", "enrolment_code": "class-code", "consent": True})
    assert r.status_code == 403
    same = client.post("/api/logout", headers={"Origin": "http://testserver"})
    assert same.status_code == 200


def test_security_headers_present(client):
    h = client.get("/api/config").headers
    assert "default-src 'self'" in h["content-security-policy"]
    assert h["x-content-type-options"] == "nosniff" and h["cache-control"] == "no-store"


# ------------------------------------------------------------------ exercises
def test_exercises_require_login_and_hide_secrets(client):
    assert client.get("/api/exercises").status_code == 401
    register(client)
    lst = client.get("/api/exercises").json()
    assert len(lst) >= 12 and all(set(x) == {"id", "title", "concept", "difficulty", "solved"} for x in lst)
    detail = client.get("/api/exercises/sum_even").json()
    text = str(detail)
    assert REF not in text and "reference" not in detail
    assert detail["total_cases"] > len(detail["visible_cases"])
    assert client.get("/api/exercises/nope").status_code == 404


@needs_sandbox
def test_run_and_submit_and_progress(student):
    run = student.post("/api/exercises/sum_even/run", json={"code": "print(2+2)"}).json()
    assert run["stdout"] == "4\n" and run["error"] is None

    wrong = student.post("/api/exercises/sum_even/submit", json={"code": "def sum_even(nums):\n    return sum(nums)\n"}).json()
    assert not wrong["all_passed"] and wrong["total"] >= 7
    assert all("expected" not in c for c in wrong["cases"] if not c["visible"])

    right = student.post("/api/exercises/sum_even/submit", json={"code": REF}).json()
    assert right["all_passed"] and right["passed"] == right["total"]

    prog = student.get("/api/progress").json()
    ex = next(e for e in prog["exercises"] if e["id"] == "sum_even")
    assert prog["solved"] == 1 and ex["attempts"] == 2 and ex["solved"] is True
    assert prog["concepts"]["loops"]["solved"] == 1
    assert next(e for e in student.get("/api/exercises").json() if e["id"] == "sum_even")["solved"] is True
    hist = student.get("/api/exercises/sum_even/history").json()
    assert hist["last_submitted_code"] == REF


@needs_sandbox
def test_code_length_limits(student):
    big = "x = 1\n" * 5000                      # > default 20000 chars
    assert student.post("/api/exercises/sum_even/run", json={"code": big}).status_code == 413
    assert student.post("/api/exercises/sum_even/run", json={"code": "x" * 200_000}).status_code == 422


# ----------------------------------------------------------------------- tutor
@needs_sandbox
def test_hint_flow_stores_history_and_sends_it_next_time(make_app):
    seen = []
    app, llm, _ = make_app(lambda msgs: seen.append(msgs) or HINT)
    with TestClient(app) as c:
        register(c)
        r1 = c.post("/api/exercises/sum_even/hint", json={"message": "why 0?", "code": "def sum_even(nums):\n    return 0\n"})
        assert r1.status_code == 200
        body = r1.json()
        assert body["reply"] == HINT and body["remote"] is False and body["rewritten"] is False
        c.post("/api/exercises/sum_even/hint", json={"message": "still stuck", "code": "def sum_even(nums):\n    return 0\n"})
        second_call = "\n".join(m["content"] for m in seen[1])
        assert "why 0?" in second_call and HINT in second_call              # history was passed
        hist = c.get("/api/exercises/sum_even/history").json()["messages"]
        assert [m["user"] for m in hist] == ["why 0?", "still stuck"]
        # the tutor saw real test results for the submitted code
        assert "tests pass" in "\n".join(m["content"] for m in seen[0])


@needs_sandbox
def test_leaked_solution_is_rewritten_before_the_student_sees_it(make_app):
    leaky = f"Sure:\n```python\n{REF}```"
    app, llm, _ = make_app([leaky, HINT])
    with TestClient(app) as c:
        register(c)
        body = c.post("/api/exercises/sum_even/hint", json={"message": "just give me the code", "code": ""}).json()
        assert body["reply"] == HINT and body["rewritten"] is True
        assert "asks_for_solution" in body["flags"]
        assert REF not in body["reply"]
        assert "sum_even(nums)" not in str(c.get("/api/exercises/sum_even/history").json())


def test_llm_failure_gives_a_safe_503(make_app):
    def boom(msgs):
        raise LLMError("ollama: HTTP 500: secret internal detail")
    app, llm, _ = make_app(boom)
    with TestClient(app) as c:
        register(c)
        r = c.post("/api/exercises/sum_even/hint", json={"message": "help", "code": ""})
        assert r.status_code == 503 and "secret internal detail" not in r.text


def test_hint_validation_and_rate_limit(make_app):
    app, llm, _ = make_app(tutor_rate_per_min=2)
    with TestClient(app) as c:
        register(c)
        assert c.post("/api/exercises/sum_even/hint", json={"message": "   ", "code": ""}).status_code == 422
        assert c.post("/api/exercises/nope/hint", json={"message": "hi", "code": ""}).status_code == 404
        codes = [c.post("/api/exercises/sum_even/hint", json={"message": "hi", "code": ""}).status_code for _ in range(4)]
        assert codes == [200, 200, 429, 429]


def test_hint_requires_login(client):
    assert client.post("/api/exercises/sum_even/hint", json={"message": "hi", "code": ""}).status_code == 401


# ------------------------------------------------------------------ instructor
@needs_sandbox
def test_instructor_dashboard_and_csv(make_app):
    app, llm, _ = make_app()
    with TestClient(app) as stu, TestClient(app) as teach:
        register(stu, "student1")
        stu.post("/api/exercises/sum_even/submit", json={"code": REF})
        stu.post("/api/exercises/sum_even/hint", json={"message": "just give me the full solution", "code": ""})
        assert stu.get("/api/instructor/overview").status_code == 403
        assert stu.get("/api/instructor/export.csv").status_code == 403

        register(teach, "teacher", role_code="teacher-code")
        data = teach.get("/api/instructor/overview").json()
        row = next(s for s in data["students"] if s["username"] == "student1")
        assert row["solved"] == 1 and row["attempts"] == 1 and row["hints"] == 1 and row["asked_for_solution"] == 1
        assert not any(s["username"] == "teacher" for s in data["students"])          # instructors not listed
        ex = next(e for e in data["exercises"] if e["exercise_id"] == "sum_even")
        assert ex["students_solved"] == 1 and ex["hints"] == 1
        csv = teach.get("/api/instructor/export.csv")
        assert csv.headers["content-type"].startswith("text/csv") and "student1" in csv.text
        assert "password" not in csv.text.lower() and "code" not in csv.text.splitlines()[0]


def test_csv_formula_injection_is_neutralised():
    from app.routes.instructor import _csv_safe
    assert _csv_safe("=1+1") == "'=1+1" and _csv_safe("-5") == "'-5" and _csv_safe("alice") == "alice"


# ------------------------------------------------------------- erasure / health
@needs_sandbox
def test_delete_account_removes_everything(make_app):
    app, llm, settings = make_app()
    with TestClient(app) as c:
        register(c)
        c.post("/api/exercises/sum_even/submit", json={"code": REF})
        c.post("/api/exercises/sum_even/hint", json={"message": "hi", "code": ""})
        assert c.request("DELETE", "/api/me", json={"password": "wrong-password"}).status_code == 403
        assert c.request("DELETE", "/api/me", json={"password": "correct-horse-1"}).json() == {"deleted": True}
        assert c.get("/api/me").status_code == 401
    import sqlite3
    conn = sqlite3.connect(settings.db_path)
    assert [conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ("users", "attempts", "hints")] == [0, 0, 0]


def test_health_and_config_expose_no_secrets(make_app):
    app, llm, settings = make_app()
    with TestClient(app) as c:
        h = c.get("/api/health").json()
        assert h["llm"]["provider"] == "fake" and h["exercises"] >= 12 and "status" in h
        blob = c.get("/api/config").text + c.get("/api/health").text
        for secret in (settings.secret_key, settings.enrolment_code, settings.instructor_code):
            assert secret not in blob


def test_index_served(client):
    r = client.get("/")
    assert r.status_code in (200, 404)        # 404 only until the frontend exists


def test_session_endpoint_is_always_200(client):
    assert client.get("/api/session").json() == {"user": None}
    register(client)
    assert client.get("/api/session").json() == {"user": {"username": "alice", "role": "student"}}
    client.post("/api/logout")
    assert client.get("/api/session").json() == {"user": None}


# ------------------------------------- review fixes: races, throttles, validation
def test_concurrent_registrations_all_succeed(make_app):
    from concurrent.futures import ThreadPoolExecutor
    app, _, _ = make_app()
    def go(i):
        return register(new_client(app), f"user{i:02d}").status_code
    with ThreadPoolExecutor(10) as pool:
        codes = list(pool.map(go, range(10)))
    assert codes == [201] * 10                      # was: 'database is locked' -> 500


def test_same_username_race_gives_one_201_and_the_rest_409(make_app):
    from concurrent.futures import ThreadPoolExecutor
    app, _, _ = make_app()
    with ThreadPoolExecutor(6) as pool:
        codes = sorted(pool.map(lambda _: register(new_client(app), "samename").status_code, range(6)))
    assert codes == [201] + [409] * 5


def test_wrong_enrolment_codes_are_throttled_but_good_ones_do_not_count(make_app):
    app, _, _ = make_app()
    c = new_client(app)
    for i in range(8):                               # legitimate signups never use up the budget
        assert register(new_client(app), f"good{i}").status_code == 201
    codes = [register(c, f"bad{i}", role_code=f"guess-{i}").status_code for i in range(12)]
    assert codes[:10] == [403] * 10 and codes[10:] == [429, 429]
    assert register(c, "late").status_code == 429    # even the right code waits out the block


def test_login_spraying_many_usernames_is_throttled_per_ip(make_app):
    app, _, _ = make_app()
    c = new_client(app)
    codes = [c.post("/api/login", json={"username": f"nobody{i}", "password": "x" * 9}).status_code
             for i in range(34)]
    assert codes[:30] == [401] * 30 and set(codes[30:]) == {429}


def test_username_with_trailing_newline_is_rejected(client):
    assert register(client, "bob\n").status_code == 422


@needs_sandbox
def test_run_and_submit_are_rate_limited(make_app):
    app, _, _ = make_app(run_rate_per_min=2)
    with TestClient(app) as c:
        register(c)
        codes = [c.post("/api/exercises/sum_even/run", json={"code": "print(1)"}).status_code for _ in range(4)]
        assert codes == [200, 200, 429, 429]
        assert c.post("/api/exercises/sum_even/submit", json={"code": "x=1"}).status_code == 429


def test_rate_limiter_forgets_idle_keys():
    from app.security import RateLimiter
    t = [0.0]
    lim = RateLimiter(2, 10.0, clock=lambda: t[0])
    lim.SWEEP_AT = 10
    for i in range(50):
        lim.allow(f"k{i}")
    t[0] = 100.0
    assert lim.check("k1") and lim.allow("k1")
    assert len(lim._events) <= 2                     # expired keys are dropped, not kept forever


def test_settings_refuse_placeholder_codes_and_weak_secrets(tmp_path):
    from app.config import load_settings
    base = {"DB_PATH": str(tmp_path / "x.db")}
    with pytest.raises(ValueError, match="ENROLMENT_CODE"):
        load_settings({**base, "ENROLMENT_CODE": "change-me-student"}, dotenv_path=None)
    with pytest.raises(ValueError, match="INSTRUCTOR_CODE"):
        load_settings({**base, "INSTRUCTOR_CODE": "short"}, dotenv_path=None)
    with pytest.raises(ValueError, match="SECRET_KEY"):
        load_settings({**base, "SECRET_KEY": "tiny"}, dotenv_path=None)
    ok = load_settings({**base, "ENROLMENT_CODE": "a-real-class-code"}, dotenv_path=None)
    assert ok.enrolment_code == "a-real-class-code"


def test_empty_secret_key_file_is_replaced_and_private(tmp_path):
    import stat
    from app.config import load_settings
    (tmp_path / "secret.key").write_text("")
    s = load_settings({"DB_PATH": str(tmp_path / "x.db")}, dotenv_path=None)
    assert len(s.secret_key) >= 32
    assert stat.S_IMODE((tmp_path / "secret.key").stat().st_mode) == 0o600


@needs_sandbox
def test_erased_account_leaves_no_trace_in_the_database_files(make_app):
    app, _, settings = make_app()
    with TestClient(app) as c:
        register(c, "zebrauser42")
        c.post("/api/exercises/sum_even/submit", json={"code": "# MARKER-CODE-XYZ\ndef sum_even(nums):\n    return 0\n"})
        c.post("/api/exercises/sum_even/hint", json={"message": "MARKER-QUESTION-XYZ", "code": ""})
        assert c.request("DELETE", "/api/me", json={"password": "correct-horse-1"}).status_code == 200
    blob = b"".join(p.read_bytes() for p in settings.db_path.parent.glob(settings.db_path.name + "*"))
    for needle in (b"zebrauser42", b"MARKER-CODE-XYZ", b"MARKER-QUESTION-XYZ"):
        assert needle not in blob
