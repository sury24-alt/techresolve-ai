"""The helpdesk workflow: which step runs next, and why."""

from langgraph.graph import END, START, StateGraph
from sqlalchemy.orm import Session

from app.agents.diagnostic import diagnostic
from app.agents.escalation import escalation
from app.agents.retrieval import retrieval
from app.agents.triage import triage
from app.agents.verification import verification
from app.schemas.chat import AssistantReply, Message
from app.workflows.responses import answer, follow_up, out_of_scope
from app.workflows.state import Context, State


def after_triage(state: State) -> str:
    return "retrieval" if state["triage"].is_it_support else "out_of_scope"


def after_retrieval(state: State) -> str:
    return "escalation" if state.get("problem") else "diagnostic"


def after_verification(state: State) -> str:
    diagnosis = state["diagnosis"]
    if state.get("problem") or diagnosis.escalation:
        return "escalation"
    return "follow_up" if diagnosis.follow_up_question else "answer"


def build_graph():
    graph = StateGraph(State, context_schema=Context)
    for step in (
        triage,
        retrieval,
        diagnostic,
        verification,
        escalation,
        answer,
        follow_up,
        out_of_scope,
    ):
        graph.add_node(step.__name__, step)

    graph.add_edge(START, "triage")
    graph.add_conditional_edges("triage", after_triage, ["retrieval", "out_of_scope"])
    graph.add_conditional_edges("retrieval", after_retrieval, ["diagnostic", "escalation"])
    graph.add_edge("diagnostic", "verification")
    graph.add_conditional_edges(
        "verification", after_verification, ["answer", "follow_up", "escalation"]
    )
    for last_step in ("answer", "follow_up", "escalation", "out_of_scope"):
        graph.add_edge(last_step, END)
    return graph.compile()


helpdesk = build_graph()


def run(session: Session, messages: list[Message]) -> AssistantReply:
    result = helpdesk.invoke({"messages": messages}, context=Context(session=session))
    return result["response"]
