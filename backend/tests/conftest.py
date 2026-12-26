import os

import pytest

# app.config needs DATABASE_URL at import time. This default matches docker-compose.yml.
os.environ.setdefault(
    "DATABASE_URL", "postgresql+psycopg://techresolve:techresolve@localhost:5432/techresolve"
)

os.environ.setdefault("JWT_SECRET", "test-secret-that-is-long-enough-for-hs256")

from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app.api import auth, chat  # noqa: E402
from app.database.session import engine, get_session  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(autouse=True)
def no_earlier_attempts():
    """Rate limits count across requests, so clear them between tests."""
    for limit in (auth.failed_logins, auth.registrations, chat.messages):
        limit.events.clear()


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture
def db(client):
    """A real database session that the API uses too. Everything is rolled back at the end."""
    with engine.connect() as connection:
        transaction = connection.begin()
        # Commits inside the app only release a savepoint, so the rollback still works.
        with Session(connection, join_transaction_mode="create_savepoint") as session:
            app.dependency_overrides[get_session] = lambda: session
            yield session
            app.dependency_overrides.clear()
        transaction.rollback()
