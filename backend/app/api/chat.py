"""Chat endpoint: the main entry point for employees."""

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_session
from app.llm.client import LLMError
from app.schemas.chat import ChatRequest, ChatResponse
from app.workflows import graph

logger = logging.getLogger(__name__)
router = APIRouter(tags=["chat"])


@router.post("/chat", responses={503: {"description": "The AI service is unavailable"}})
def chat(request: ChatRequest, session: Annotated[Session, Depends(get_session)]) -> ChatResponse:
    """Answer with cited steps, ask a follow-up question, or prepare a ticket for a human."""
    try:
        return graph.run(session, request.messages)
    except LLMError as error:
        logger.exception("The helpdesk workflow failed")
        raise HTTPException(503, "The AI service is unavailable. Try again in a minute.") from error
