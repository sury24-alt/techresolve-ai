"""Chat: the main entry point for employees."""

import logging

from fastapi import APIRouter, HTTPException

from app.api.dependencies import CurrentUser, Limit, Offset, SessionDep
from app.llm.client import LLMError
from app.schemas.chat import ChatRequest, ChatResponse, Feedback
from app.schemas.fields import Id
from app.schemas.tickets import ConversationSummary, ConversationView, OwnConversationView
from app.security.rate_limit import RateLimit
from app.services import conversations, tickets

logger = logging.getLogger(__name__)
router = APIRouter(tags=["chat"])
messages = RateLimit(limit=6, minutes=1)


@router.post("/chat", responses={503: {"description": "The AI service is unavailable"}})
def chat(request: ChatRequest, user: CurrentUser, session: SessionDep) -> ChatResponse:
    """Answer with cited steps, ask a follow-up question, or open a ticket for a human."""
    messages.check(user.id)
    messages.add(user.id)
    try:
        return conversations.reply_to(session, user, request)
    except conversations.ConversationNotFoundError as error:
        raise HTTPException(404, "Conversation not found") from error
    except conversations.DailyLimitError as error:
        raise HTTPException(
            429, "You reached the daily limit for AI answers. Try again tomorrow."
        ) from error
    except LLMError as error:
        logger.exception("The helpdesk workflow failed")
        raise HTTPException(503, "The AI service is unavailable. Try again in a minute.") from error


@router.get("/conversations")
def list_conversations(
    user: CurrentUser, session: SessionDep, limit: Limit = 50, offset: Offset = 0
) -> list[ConversationSummary]:
    """Your own conversations, newest first."""
    return conversations.list_own(session, user, limit, offset)


@router.get("/conversations/{conversation_id}")
def get_conversation(
    conversation_id: Id, user: CurrentUser, session: SessionDep
) -> OwnConversationView:
    conversation = conversations.find_own(session, user, conversation_id)
    if conversation is None:
        raise HTTPException(404, "Conversation not found")
    ticket = tickets.find_open(session, conversation)
    return OwnConversationView(
        **ConversationView.model_validate(conversation).model_dump(),
        open_ticket_id=ticket.id if ticket else None,
    )


@router.put("/messages/{message_id}/feedback", status_code=204)
def give_feedback(message_id: Id, feedback: Feedback, user: CurrentUser, session: SessionDep):
    """Say whether an AI reply helped. Sending it again replaces the earlier answer."""
    if not conversations.save_feedback(session, user, message_id, feedback.helpful):
        raise HTTPException(404, "Message not found")
