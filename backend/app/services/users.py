"""Accounts: registration, login and roles."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import User
from app.schemas.users import Registration
from app.security.passwords import hash_password, verify_password


class EmailTakenError(Exception):
    pass


def register(session: Session, registration: Registration) -> User:
    """Create an employee account. Only an admin can give someone a higher role."""
    user = User(
        email=registration.email,
        password_hash=hash_password(registration.password),
        role="employee",
    )
    session.add(user)
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise EmailTakenError from error
    return user


def authenticate(session: Session, email: str, password: str) -> User | None:
    user = find_by_email(session, email)
    matches = verify_password(password, user.password_hash if user else None)
    return user if matches else None


def find_by_email(session: Session, email: str) -> User | None:
    return session.scalar(select(User).where(User.email == email.strip().lower()))
