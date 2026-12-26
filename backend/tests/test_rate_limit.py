import pytest
from fastapi import HTTPException

from app.security import rate_limit
from app.security.rate_limit import RateLimit


@pytest.fixture
def clock(monkeypatch):
    now = [1000.0]
    monkeypatch.setattr(rate_limit.time, "monotonic", lambda: now[0])
    return now


def test_limit_applies_per_key_and_ends_after_the_window(clock):
    limit = RateLimit(limit=2, minutes=1)
    for _ in range(2):
        limit.check("ana")
        limit.add("ana")

    with pytest.raises(HTTPException) as error:
        limit.check("ana")
    assert error.value.status_code == 429
    limit.check("bob")

    clock[0] += 61
    limit.check("ana")


def test_idle_keys_are_removed(clock, monkeypatch):
    monkeypatch.setattr(rate_limit, "MAX_KEYS", 3)
    limit = RateLimit(limit=2, minutes=1)
    for key in range(3):
        limit.add(key)

    clock[0] += 61
    limit.add("new")

    assert list(limit.events) == ["new"]
