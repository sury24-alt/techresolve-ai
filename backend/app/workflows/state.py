"""The data that LangGraph passes from step to step."""

from dataclasses import dataclass
from typing import TypedDict

from sqlalchemy.orm import Session

from app.agents.outputs import Diagnosis, Triage
from app.schemas.chat import AssistantReply, Message


@dataclass(frozen=True)
class Evidence:
    document_id: str
    title: str
    section: str
    content: str


@dataclass(frozen=True)
class Context:
    """Things the steps need that are not part of the conversation."""

    session: Session


class State(TypedDict, total=False):
    messages: list[Message]
    triage: Triage
    evidence: list[Evidence]
    diagnosis: Diagnosis
    # Set when a human must take over because the AI could not give a safe answer.
    problem: str
    response: AssistantReply
