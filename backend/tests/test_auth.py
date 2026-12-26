from datetime import UTC, datetime, timedelta

import jwt
import pytest
from pydantic import ValidationError

from app.config import Settings, settings
from app.models import User
from app.security.tokens import create_token, read_token

PASSWORD = "correct horse battery"


@pytest.fixture
def account(client, db) -> dict:
    response = client.post("/auth/register", json={"email": "Ana@Corp.com", "password": PASSWORD})
    assert response.status_code == 201
    return response.json()


def login(client, email="ana@corp.com", password=PASSWORD):
    return client.post("/auth/login", data={"username": email, "password": password})


@pytest.mark.integration
def test_register_login_and_read_profile(client, db, account):
    token = login(client, email="ANA@corp.com").json()["access_token"]

    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert response.json() == {"id": account["id"], "email": "ana@corp.com", "role": "employee"}
    assert PASSWORD not in db.get(User, account["id"]).password_hash


@pytest.mark.integration
def test_wrong_password_and_unknown_email_look_the_same(client, account):
    wrong = login(client, password="wrong password")
    unknown = login(client, email="nobody@corp.com")

    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json()


@pytest.mark.integration
def test_guessing_a_password_is_stopped(client, account):
    for _ in range(10):
        assert login(client, password="wrong password").status_code == 401

    # The right password no longer helps, in any letter case of the email.
    assert login(client).status_code == 429
    assert login(client, email="ANA@corp.com").status_code == 429
    assert login(client, email="bob@corp.com").status_code == 401


@pytest.mark.integration
def test_one_account_per_email_in_any_letter_case(client, account):
    response = client.post("/auth/register", json={"email": "ANA@CORP.COM", "password": PASSWORD})

    assert response.status_code == 409


@pytest.mark.integration
def test_nobody_can_register_as_admin(client, db):
    body = {"email": "eve@corp.com", "password": PASSWORD, "role": "admin"}

    assert client.post("/auth/register", json=body).json()["role"] == "employee"


@pytest.mark.integration
def test_token_of_a_missing_user_is_rejected(client, db):
    headers = {"Authorization": f"Bearer {create_token(999_999_999)}"}

    assert client.get("/auth/me", headers=headers).status_code == 401


def test_app_refuses_a_weak_secret_without_printing_it():
    with pytest.raises(ValidationError) as error:
        Settings(jwt_secret="hunter2")

    assert "hunter2" not in str(error.value)


@pytest.mark.parametrize("scheme", ["postgres", "postgresql", "postgresql+psycopg"])
def test_database_url_gets_the_driver_name(scheme):
    url = Settings(database_url=f"{scheme}://user:pass@host/db").database_url

    assert url == "postgresql+psycopg://user:pass@host/db"


def test_short_password_is_rejected(client):
    body = {"email": "ana@corp.com", "password": "short"}

    assert client.post("/auth/register", json=body).status_code == 422


def test_forged_and_expired_tokens_are_rejected():
    later = datetime.now(UTC) + timedelta(hours=1)
    claims = {"sub": "1", "exp": later}

    assert read_token(create_token(7)) == 7
    assert read_token(jwt.encode(claims, "x" * 40, "HS256")) is None
    assert read_token(jwt.encode(claims, None, "none")) is None
    assert read_token(jwt.encode({"sub": "1"}, settings.jwt_secret, "HS256")) is None
    expired = {"sub": "1", "exp": datetime.now(UTC) - timedelta(seconds=1)}
    assert read_token(jwt.encode(expired, settings.jwt_secret, "HS256")) is None
    assert read_token("rubbish") is None


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("POST", "/chat"),
        ("POST", "/search"),
        ("GET", "/conversations"),
        ("GET", "/conversations/1"),
        ("PUT", "/messages/1/feedback"),
        ("GET", "/documents/KB-NET-001"),
        ("GET", "/tickets"),
        ("GET", "/tickets/1"),
        ("PATCH", "/tickets/1"),
        ("GET", "/users"),
        ("PATCH", "/users/1/role"),
        ("GET", "/auth/me"),
    ],
)
def test_login_is_required(client, method, path):
    assert client.request(method, path, json={}).status_code == 401
