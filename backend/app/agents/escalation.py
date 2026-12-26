"""Escalation: prepares a ticket for a human."""

from app.schemas.chat import AssistantReply, Team, TicketDraft
from app.workflows.responses import cited_steps
from app.workflows.state import State

TEAMS: dict[str, Team] = {
    "network": "Network",
    "email": "Email",
    "security": "Security",
    "account": "Identity",
    "hardware": "Hardware",
    "software": "Software",
    "other": "Service Desk",
}


def escalation(state: State) -> State:
    triage = state["triage"]
    problem = state.get("problem")
    if problem:
        # The draft was missing or rejected, so none of it may reach the employee.
        ticket = TicketDraft(
            team=TEAMS[triage.category],
            priority=triage.priority,
            summary=triage.summary,
            reason=problem,
        )
        steps, sources = [], []
        message = "I could not find a reliable answer to this, so a support engineer should help."
    else:
        diagnosis = state["diagnosis"]
        ticket = TicketDraft(**diagnosis.escalation.model_dump(), summary=triage.summary)
        steps, sources = cited_steps(state)
        message = f"This needs the {ticket.team} team."
        if steps:
            message += " Until they take over, do this:"

    return {
        "response": AssistantReply(
            outcome="escalate",
            message=message,
            steps=steps,
            sources=sources,
            ticket_draft=ticket,
        )
    }
