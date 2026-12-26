"""Health endpoint, used by developers, Docker and the hosting platform."""

import logging

from fastapi import APIRouter, Response, status
from sqlalchemy.exc import SQLAlchemyError

from app.database.session import check_database
from app.schemas.health import HealthResponse

logger = logging.getLogger(__name__)
router = APIRouter(tags=["health"])


@router.get("/live")
def live() -> dict[str, str]:
    """Say that the API runs. The hosting platform checks this every few seconds, and restarts
    the API if it fails, so it must not depend on the database."""
    return {"status": "ok"}


@router.get("/health", responses={503: {"model": HealthResponse}})
def health(response: Response) -> HealthResponse:
    """Return 200 when Postgres and pgvector are ready, otherwise 503."""
    try:
        pgvector = check_database()
    except SQLAlchemyError:
        # Log the details, but do not expose hosts or credentials to the caller.
        logger.exception("Database health check failed")
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return HealthResponse(status="unavailable", database="disconnected", pgvector=None)

    if pgvector is None:
        logger.error("The pgvector extension is not installed")
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return HealthResponse(status="unavailable", database="connected", pgvector=None)

    return HealthResponse(status="ok", database="connected", pgvector=pgvector)
