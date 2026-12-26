"""Login tokens (JWT). A token is signed, so the API can trust the user id inside it."""

from datetime import UTC, datetime, timedelta

import jwt

from app.config import settings

ALGORITHM = "HS256"


def create_token(user_id: int) -> str:
    # The role is not in the token. It is read from the database on every request, so a role
    # change takes effect immediately.
    expires = datetime.now(UTC) + timedelta(minutes=settings.access_token_minutes)
    return jwt.encode({"sub": str(user_id), "exp": expires}, settings.jwt_secret, ALGORITHM)


def read_token(token: str) -> int | None:
    """Return the user id, or None if the token is forged, expired or malformed."""
    try:
        claims = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[ALGORITHM],
            options={"require": ["sub", "exp"]},
        )
        return int(claims["sub"])
    except (jwt.InvalidTokenError, ValueError):
        return None
