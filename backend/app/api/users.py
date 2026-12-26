"""User management, for admins."""

from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from app.api.dependencies import AdminUser, Limit, Offset, SessionDep
from app.models import User
from app.schemas.fields import Id
from app.schemas.users import RoleChange, UserView

router = APIRouter(prefix="/users", tags=["users"])


@router.get("")
def list_users(
    admin: AdminUser, session: SessionDep, limit: Limit = 50, offset: Offset = 0
) -> list[UserView]:
    return session.scalars(select(User).order_by(User.id).limit(limit).offset(offset))


@router.patch("/{user_id}/role")
def change_role(user_id: Id, change: RoleChange, admin: AdminUser, session: SessionDep) -> UserView:
    if user_id == admin.id:
        # Otherwise the last admin could lock everyone out of user management.
        raise HTTPException(409, "You cannot change your own role")
    user = session.get(User, user_id)
    if user is None:
        raise HTTPException(404, "User not found")
    user.role = change.role
    session.commit()
    return user
