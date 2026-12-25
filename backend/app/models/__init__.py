"""SQLAlchemy ORM models, one class per database table."""

from app.models.base import Base
from app.models.document_chunk import DocumentChunk

__all__ = ["Base", "DocumentChunk"]
