"""Knowledge base documents, so that people can open a citation."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Path

from app.api.dependencies import CurrentUser, SessionDep
from app.schemas.documents import DocumentView
from app.services import documents

router = APIRouter(tags=["documents"])


@router.get("/documents/{document_id}")
def get_document(
    document_id: Annotated[str, Path(pattern=r"^[A-Z0-9-]{1,30}$")],
    user: CurrentUser,
    session: SessionDep,
) -> DocumentView:
    document = documents.find(session, document_id)
    if document is None:
        raise HTTPException(404, "Document not found")
    return document
