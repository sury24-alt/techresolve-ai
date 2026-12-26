from sqlalchemy import DateTime, func
from sqlalchemy.orm import DeclarativeBase, MappedColumn, mapped_column


class Base(DeclarativeBase):
    """Parent of every table model. Alembic reads the tables from its metadata."""


def created_at_column() -> MappedColumn:
    return mapped_column(DateTime(timezone=True), server_default=func.now())
