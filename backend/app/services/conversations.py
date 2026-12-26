"""Conversations: runs the AI workflow and saves what was said."""

from datetime import timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import settings
from app.models import Conversation, ConversationMessage, User
from app.schemas.chat import AssistantReply, ChatRequest, ChatResponse, Message
from app.services import tickets
from app.workflows import graph

# How many earlier messages the AI sees.
MAX_HISTORY = 10
MAX_TITLE_LENGTH = 80


class ConversationNotFoundError(Exception):
    pass


class DailyLimitError(Exception):
    pass


def reply_to(session: Session, user: User, request: ChatRequest) -> ChatResponse:
    """Answer a message. Nothing is saved if the AI fails, so the user can send it again."""
    if count_last_day(session, user) >= settings.chat_messages_per_day:
        raise DailyLimitError

    conversation = None
    history = []
    if request.conversation_id is not None:
        conversation = find_own(session, user, request.conversation_id)
        if conversation is None:
            raise ConversationNotFoundError
        history = [
            Message(role=message.role, content=message.content)
            for message in conversation.messages[-MAX_HISTORY:]
        ]

    reply = graph.run(session, [*history, Message(role="user", content=request.message)])

    if conversation is None:
        conversation = Conversation(user_id=user.id, title=request.message[:MAX_TITLE_LENGTH])
        session.add(conversation)
        session.flush()
    else:
        # Two messages sent at the same time must not open two tickets.
        session.refresh(conversation, with_for_update=True)

    question = ConversationMessage(
        conversation_id=conversation.id, role="user", content=request.message
    )
    answer = ConversationMessage(
        conversation_id=conversation.id,
        role="assistant",
        content=as_text(reply),
        reply=reply.model_dump(),
    )
    session.add_all([question, answer])
    session.flush()
    if reply.ticket_draft:
        ticket = tickets.escalate(session, conversation, reply.ticket_draft)
    else:
        ticket = tickets.find_open(session, conversation)

    response = ChatResponse(
        **reply.model_dump(),
        conversation_id=conversation.id,
        message_id=answer.id,
        ticket_id=ticket.id if ticket else None,
    )
    session.commit()
    return response


def count_last_day(session: Session, user: User) -> int:
    """Count the user's messages in the database, so that a restart does not reset the limit."""
    return session.scalar(
        select(func.count(ConversationMessage.id))
        .join(Conversation, Conversation.id == ConversationMessage.conversation_id)
        .where(
            Conversation.user_id == user.id,
            ConversationMessage.role == "user",
            ConversationMessage.created_at > func.now() - timedelta(days=1),
        )
    )


def as_text(reply: AssistantReply) -> str:
    """Write the reply as plain text, so that the AI can see which steps it already gave."""
    steps = [f"{number}. {step.text}" for number, step in enumerate(reply.steps, 1)]
    return "\n".join([reply.message, *steps])


def list_own(session: Session, user: User, limit: int, offset: int) -> list[Conversation]:
    return list(
        session.scalars(
            select(Conversation)
            .where(Conversation.user_id == user.id)
            .order_by(Conversation.id.desc())
            .limit(limit)
            .offset(offset)
        )
    )


def find_own(session: Session, user: User, conversation_id: int) -> Conversation | None:
    return session.scalar(
        select(Conversation).where(
            Conversation.id == conversation_id, Conversation.user_id == user.id
        )
    )


def save_feedback(session: Session, user: User, message_id: int, helpful: bool) -> bool:
    """Record whether an AI reply helped. Returns False if the user has no such reply."""
    message = session.scalar(
        select(ConversationMessage)
        .join(Conversation, Conversation.id == ConversationMessage.conversation_id)
        .where(
            ConversationMessage.id == message_id,
            ConversationMessage.role == "assistant",
            Conversation.user_id == user.id,
        )
    )
    if message is None:
        return False
    message.helpful = helpful
    session.commit()
    return True
