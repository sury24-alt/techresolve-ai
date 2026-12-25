"""Database engine and the connectivity check used by /health."""

from sqlalchemy import create_engine, text

from app.config import settings

# pool_pre_ping replaces connections that died, for example after a DB restart.
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    connect_args={"connect_timeout": 3},
)


def check_database() -> str | None:
    """Return the installed pgvector version, or None if it is not installed.

    Raises SQLAlchemyError when the database cannot be reached.
    """
    with engine.connect() as connection:
        return connection.scalar(
            text("SELECT extversion FROM pg_extension WHERE extname = 'vector'")
        )
