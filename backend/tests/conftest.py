"""
Shared pytest fixtures.

Uses SQLite in-memory to avoid needing a running PostgreSQL instance.
`with_for_update()` calls are patched to a no-op because SQLite does not
support SELECT ... FOR UPDATE syntax.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Query, sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

# ── SQLite in-memory engine ────────────────────────────────────────────────
# StaticPool forces all connections to reuse the same underlying SQLite
# connection so that tables created by create_all() are visible to every
# session, including those created inside TestClient request handlers.
_engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
_TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=_engine)


# Patch Query.with_for_update so SQLite doesn't choke on FOR UPDATE syntax.
# In production (PostgreSQL) this is used for row-level locking; the behaviour
# under test is functionally identical because SQLite is single-writer.
_original_with_for_update = Query.with_for_update


def _noop_with_for_update(self, **_kwargs):
    return self


Query.with_for_update = _noop_with_for_update  # type: ignore[method-assign]


# ── Fixtures ───────────────────────────────────────────────────────────────

@pytest.fixture(autouse=True)
def _reset_db():
    """Recreate all tables before each test and drop them after."""
    Base.metadata.create_all(bind=_engine)
    yield
    Base.metadata.drop_all(bind=_engine)


@pytest.fixture()
def db(_reset_db):
    """Raw SQLAlchemy session — use for direct service-layer tests."""
    session = _TestingSession()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(_reset_db):
    """FastAPI TestClient wired to the in-memory SQLite DB."""
    def _override_get_db():
        session = _TestingSession()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# ── Helpers ────────────────────────────────────────────────────────────────

def make_book(client: TestClient, **overrides) -> dict:
    payload = {"title": "Test Book", "author": "Test Author", "total_copies": 2, **overrides}
    r = client.post("/api/books", json=payload)
    assert r.status_code == 201, r.text
    return r.json()


def make_member(client: TestClient, **overrides) -> dict:
    payload = {"name": "Test User", "email": "test@example.com", **overrides}
    r = client.post("/api/members", json=payload)
    assert r.status_code == 201, r.text
    return r.json()


def borrow(client: TestClient, book_id: int, member_id: int) -> dict:
    r = client.post("/api/borrowings", json={"book_id": book_id, "member_id": member_id})
    assert r.status_code == 201, r.text
    return r.json()
