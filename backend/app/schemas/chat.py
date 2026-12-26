from typing import Literal

from pydantic import BaseModel

from app.schemas.fields import Id, Text

Category = Literal["network", "email", "security", "account", "hardware", "software", "other"]
Priority = Literal["low", "medium", "high", "critical"]
Team = Literal["Network", "Email", "Security", "Identity", "Hardware", "Software", "Service Desk"]


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    # Leave out to start a new conversation.
    conversation_id: Id | None = None
    message: Text


class Step(BaseModel):
    text: str
    document_id: str


class Source(BaseModel):
    document_id: str
    title: str


class TicketDraft(BaseModel):
    """What a human needs to take over."""

    team: Team
    priority: Priority
    summary: str
    reason: str


class AssistantReply(BaseModel):
    outcome: Literal["answer", "follow_up", "escalate", "out_of_scope"]
    message: str
    steps: list[Step] = []
    sources: list[Source] = []
    ticket_draft: TicketDraft | None = None


class ChatResponse(AssistantReply):
    conversation_id: int
    # Needed to send feedback on this reply.
    message_id: int
    # Set when the reply led to a ticket, or belongs to one that is already open.
    ticket_id: int | None


class Feedback(BaseModel):
    helpful: bool
