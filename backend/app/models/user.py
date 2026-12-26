from datetime import datetime

from sqlalchemy import CheckConstraint, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, created_at_column


class User(Base):
    __tablename__ = "users"
    __table_args__ = (CheckConstraint("role IN ('employee', 'support', 'admin')", name="role"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    # Always stored in lower case, so that one address cannot have two accounts.
    email: Mapped[str] = mapped_column(Text, unique=True)
    password_hash: Mapped[str] = mapped_column(Text)
    role: Mapped[str] = mapped_column(Text, default="employee")
    created_at: Mapped[datetime] = created_at_column()
