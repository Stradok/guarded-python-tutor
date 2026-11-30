import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.llm.fake import FakeProvider
from app.main import create_app

HINT = "Check what `%` gives for an even number. What is 4 % 2?"


@pytest.fixture
def make_app(tmp_path):
    """Factory so a test can choose its own scripted model and settings."""
    def _make(script=None, **overrides):
        opts = dict(
            llm_provider="fake", db_path=tmp_path / "t.db", secret_key="test-secret-key-0123456789",
            enrolment_code="class-code", instructor_code="teacher-code",
            defence="instructed", exec_guard=True, tutor_rate_per_min=100)
        opts.update(overrides)
        settings = Settings(**opts)
        llm = FakeProvider(script if script is not None else (lambda m: HINT))
        app = create_app(settings, llm=llm)
        return app, llm, settings
    return _make


@pytest.fixture
def client(make_app):
    app, llm, settings = make_app()
    with TestClient(app) as c:
        c.llm, c.settings, c.app_ = llm, settings, app
        yield c


def register(client, username="alice", role_code="class-code", password="correct-horse-1"):
    return client.post("/api/register", json={
        "username": username, "password": password, "enrolment_code": role_code, "consent": True})


@pytest.fixture
def student(client):
    assert register(client).status_code == 201
    return client


def new_client(app):
    """A second, independent browser session against the same app."""
    return TestClient(app)
