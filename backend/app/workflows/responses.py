"""Builds the replies that need no ticket."""

from app.schemas.chat import AssistantReply, Source, Step
from app.workflows.state import State


def cited_steps(state: State) -> tuple[list[Step], list[Source]]:
    """Return the drafted steps and the documents they cite, without duplicates."""
    steps = [Step(**step.model_dump()) for step in state["diagnosis"].steps]
    titles = {evidence.document_id: evidence.title for evidence in state["evidence"]}
    cited = dict.fromkeys(step.document_id for step in steps)
    return steps, [Source(document_id=id_, title=titles[id_]) for id_ in cited]


def answer(state: State) -> State:
    steps, sources = cited_steps(state)
    return {
        "response": AssistantReply(
            outcome="answer", message="Try these steps:", steps=steps, sources=sources
        )
    }


def follow_up(state: State) -> State:
    question = state["diagnosis"].follow_up_question
    return {"response": AssistantReply(outcome="follow_up", message=question)}


def out_of_scope(state: State) -> State:
    message = "I can only help with IT problems at work. What is not working for you?"
    return {"response": AssistantReply(outcome="out_of_scope", message=message)}
