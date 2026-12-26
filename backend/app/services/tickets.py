"""Tickets: created by the AI, handled by the support team, with a full history."""

from typing import get_args

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models import Conversation, Ticket, TicketEvent, User
from app.schemas.chat import Priority, Team, TicketDraft
from app.schemas.tickets import TicketStatus, TicketUpdate

STAFF = {"support", "admin"}


class InvalidAssigneeError(Exception):
    pass


def escalate(session: Session, conversation: Conversation, draft: TicketDraft) -> Ticket:
    """Save the AI's draft as a ticket, or update the open one of the same conversation.

    The caller must lock the conversation and commit.
    """
    ticket = find_open(session, conversation, lock=True)
    if ticket is None:
        ticket = Ticket(
            conversation_id=conversation.id,
            created_by_id=conversation.user_id,
            **draft.model_dump(),
        )
        ticket.events.append(TicketEvent(action="created"))
        session.add(ticket)
        session.flush()
    elif rank(draft.priority) > rank(ticket.priority):
        # The problem turned out to be more serious, so the right team must see it.
        change(ticket, draft.model_dump(), actor=None)
    return ticket


def find_open(session: Session, conversation: Conversation, lock: bool = False) -> Ticket | None:
    query = (
        select(Ticket)
        .where(Ticket.conversation_id == conversation.id, Ticket.status != "resolved")
        .order_by(Ticket.id.desc())
        .limit(1)
    )
    return session.scalar(query.with_for_update() if lock else query)


def rank(priority: str) -> int:
    return get_args(Priority).index(priority)


def list_visible(
    session: Session,
    user: User,
    status: TicketStatus | None,
    team: Team | None,
    limit: int,
    offset: int,
) -> list[Ticket]:
    query = (
        visible_to(user)
        .options(joinedload(Ticket.created_by), joinedload(Ticket.assigned_to))
        .order_by(Ticket.id.desc())
        .limit(limit)
        .offset(offset)
    )
    if status:
        query = query.where(Ticket.status == status)
    if team:
        query = query.where(Ticket.team == team)
    return list(session.scalars(query))


def find_visible(session: Session, user: User, ticket_id: int) -> Ticket | None:
    return session.scalar(visible_to(user).where(Ticket.id == ticket_id))


def visible_to(user: User):
    """Employees see only their own tickets. The support team sees all of them."""
    query = select(Ticket)
    return query if user.role in STAFF else query.where(Ticket.created_by_id == user.id)


def update(session: Session, actor: User, ticket_id: int, request: TicketUpdate) -> Ticket | None:
    ticket = session.get(Ticket, ticket_id, with_for_update=True)
    if ticket is None:
        return None

    values = request.model_dump(exclude_unset=True, exclude={"note"})
    if values.get("assigned_to_id") is not None:
        assignee = session.get(User, values["assigned_to_id"])
        if assignee is None or assignee.role not in STAFF:
            raise InvalidAssigneeError
    change(ticket, values, actor, request.note)
    session.commit()
    return ticket


def change(ticket: Ticket, values: dict, actor: User | None, note: str | None = None) -> None:
    """Set the values and record the ones that are different in the ticket history."""
    changes = {}
    for field, new in values.items():
        old = getattr(ticket, field)
        if new != old:
            changes[field] = [old, new]
            setattr(ticket, field, new)
    if changes or note:
        ticket.events.append(TicketEvent(actor=actor, action="updated", changes=changes, note=note))
