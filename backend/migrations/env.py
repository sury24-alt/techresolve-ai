"""Alembic setup. Compares app/models with the database and runs migrations."""

from alembic import context

from app.database.session import engine
from app.models import Base

with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
