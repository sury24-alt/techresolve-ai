"""Reply formats for the LLM. Groq guarantees that its replies match them."""

from pydantic import Field

from app.llm.client import LLMOutput
from app.schemas.chat import Category, Priority, Team


class Triage(LLMOutput):
    is_it_support: bool = Field(description="False if this is not a workplace IT problem.")
    category: Category
    priority: Priority
    summary: str = Field(description="The problem in one sentence, for a support engineer.")
    search_query: str = Field(description="A standalone search query for the knowledge base.")


class DraftStep(LLMOutput):
    text: str
    document_id: str = Field(description="The id of the document that this step comes from.")


class Escalation(LLMOutput):
    team: Team
    priority: Priority
    reason: str


class Diagnosis(LLMOutput):
    # The LLM fills these in from top to bottom, so the most urgent decision comes first.
    escalation: Escalation | None
    steps: list[DraftStep]
    follow_up_question: str | None


class Verdict(LLMOutput):
    unsupported_steps: list[int] = Field(description="Numbers of steps the documents do not back.")
    is_safe: bool
    reason: str
