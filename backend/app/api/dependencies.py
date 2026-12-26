"""Shared building blocks for routes: the database session, the user and role checks."""

from typing import Annotated

from fastapi import Depends, HTTPException, Query
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.database.session import get_session
from app.models import User
from app.security.tokens import read_token

SessionDep = Annotated[Session, Depends(get_session)]
Limit = Annotated[int, Query(ge=1, le=100)]
Offset = Annotated[int, Query(ge=0, le=100_000)]

# Reads the "Authorization: Bearer <token>" header, and adds the Authorize button to /docs.
bearer_token = OAuth2PasswordBearer(tokenUrl="auth/login")


def get_current_user(token: Annotated[str, Depends(bearer_token)], session: SessionDep) -> User:
    user_id = read_token(token)
    user = session.get(User, user_id) if user_id is not None else None
    if user is None:
        raise HTTPException(401, "Log in again", headers={"WWW-Authenticate": "Bearer"})
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_role(*roles: str):
    def check(user: CurrentUser) -> User:
        if user.role not in roles:
            raise HTTPException(403, "Your role does not allow this")
        return user

    return check


SupportUser = Annotated[User, Depends(require_role("support", "admin"))]
AdminUser = Annotated[User, Depends(require_role("admin"))]
