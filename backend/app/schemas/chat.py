from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints, model_validator

Category = Literal["network", "email", "security", "account", "hardware", "software", "other"]
Priority = Literal["low", "medium", "high", "critical"]
Team = Literal["Network", "Email", "Security", "Identity", "Hardware", "Software", "Service Desk"]


class Message(BaseModel):
    role: Literal["user", "assistant"]
    # The pattern rejects NUL characters, which Postgres cannot store or compare.
    content: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True, min_length=1, max_length=2000, pattern=r"^[^\x00]*$"
        ),
    ]


class ChatRequest(BaseModel):
    """The conversation so far, oldest message first."""

    messages: list[Message] = Field(min_length=1, max_length=20)

    @model_validator(mode="after")
    def last_message_is_from_user(self) -> "ChatRequest":
        if self.messages[-1].role != "user":
            raise ValueError("the last message must be from the user")
        return self


class Step(BaseModel):
    text: str
    document_id: str


class Source(BaseModel):
    document_id: str
    title: str


class TicketDraft(BaseModel):
    """What a human needs to take over. It is not saved yet."""

    team: Team
    priority: Priority
    summary: str
    reason: str


class ChatResponse(BaseModel):
    outcome: Literal["answer", "follow_up", "escalate", "out_of_scope"]
    message: str
    steps: list[Step] = []
    sources: list[Source] = []
    ticket_draft: TicketDraft | None = None
