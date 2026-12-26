"""Registration and login."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm

from app.api.dependencies import CurrentUser, SessionDep
from app.schemas.users import Registration, Token, UserView
from app.security.tokens import create_token
from app.services import users

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=201)
def register(registration: Registration, session: SessionDep) -> UserView:
    """Create an employee account."""
    try:
        return users.register(session, registration)
    except users.EmailTakenError as error:
        raise HTTPException(409, "This email already has an account") from error


@router.post("/login")
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], session: SessionDep) -> Token:
    """Exchange an email (sent as username) and password for a token."""
    user = users.authenticate(session, form.username, form.password)
    if user is None:
        raise HTTPException(401, "Wrong email or password")
    return Token(access_token=create_token(user.id))


@router.get("/me")
def me(user: CurrentUser) -> UserView:
    return user
