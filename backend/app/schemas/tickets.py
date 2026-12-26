from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.chat import AssistantReply, Priority, Team
from app.schemas.fields import Id, Text
from app.schemas.users import UserView

TicketStatus = Literal["open", "in_progress", "resolved"]


class MessageView(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    role: Literal["user", "assistant"]
    content: str
    # The full reply with steps and sources. Only assistant messages have one.
    reply: AssistantReply | None
    helpful: bool | None
    created_at: datetime


class ConversationSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    created_at: datetime


class ConversationView(ConversationSummary):
    messages: list[MessageView]


class OwnConversationView(ConversationView):
    # The ticket that is not resolved yet, if there is one.
    open_ticket_id: int | None


class TicketSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    conversation_id: int
    status: TicketStatus
    team: Team
    priority: Priority
    summary: str
    reason: str
    created_by: UserView
    assigned_to: UserView | None
    created_at: datetime
    updated_at: datetime


class TicketEventView(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    # Empty when the AI assistant made the change.
    actor: UserView | None
    action: Literal["created", "updated"]
    # For each changed field, the old and the new value.
    changes: dict[str, list[Any]]
    note: str | None
    created_at: datetime


class TicketView(TicketSummary):
    conversation: ConversationView
    events: list[TicketEventView]


class TicketUpdate(BaseModel):
    """Only the fields that are sent change. Only assigned_to_id may be null, to unassign."""

    status: TicketStatus = Field(default=None)
    team: Team = Field(default=None)
    priority: Priority = Field(default=None)
    assigned_to_id: Id | None = None
    # Saved in the ticket history, which the employee can read.
    note: Text | None = None
