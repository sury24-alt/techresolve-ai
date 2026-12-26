"""Database engine, sessions and the connectivity check used by /health."""

from collections.abc import Iterator

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from app.config import settings

# pool_pre_ping replaces connections that died, for example after a DB restart.
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    connect_args={"connect_timeout": 10},
)


def get_session() -> Iterator[Session]:
    """FastAPI dependency that gives each request its own database session."""
    with Session(engine) as session:
        yield session


def check_database() -> str | None:
    """Return the installed pgvector version, or None if it is not installed.

    Raises SQLAlchemyError when the database cannot be reached.
    """
    with engine.connect() as connection:
        return connection.scalar(
            text("SELECT extversion FROM pg_extension WHERE extname = 'vector'")
        )
