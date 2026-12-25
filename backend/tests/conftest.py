import os

import pytest

# app.config needs DATABASE_URL at import time. This default matches docker-compose.yml.
os.environ.setdefault(
    "DATABASE_URL", "postgresql+psycopg://techresolve:techresolve@localhost:5432/techresolve"
)

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)
