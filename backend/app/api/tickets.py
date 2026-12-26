"""Tickets: employees follow their own, the support team works on all of them."""

from fastapi import APIRouter, HTTPException

from app.api.dependencies import CurrentUser, Limit, Offset, SessionDep, SupportUser
from app.schemas.chat import Team
from app.schemas.fields import Id
from app.schemas.tickets import TicketStatus, TicketSummary, TicketUpdate, TicketView
from app.services import tickets

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.get("")
def list_tickets(
    user: CurrentUser,
    session: SessionDep,
    status: TicketStatus | None = None,
    team: Team | None = None,
    limit: Limit = 50,
    offset: Offset = 0,
) -> list[TicketSummary]:
    """Newest first."""
    return tickets.list_visible(session, user, status, team, limit, offset)


@router.get("/{ticket_id}")
def get_ticket(ticket_id: Id, user: CurrentUser, session: SessionDep) -> TicketView:
    """Return a ticket with its conversation and history."""
    ticket = tickets.find_visible(session, user, ticket_id)
    if ticket is None:
        # The same answer for a missing ticket and for someone else's, so ids reveal nothing.
        raise HTTPException(404, "Ticket not found")
    return ticket


@router.patch("/{ticket_id}")
def update_ticket(
    ticket_id: Id, request: TicketUpdate, user: SupportUser, session: SessionDep
) -> TicketView:
    try:
        ticket = tickets.update(session, user, ticket_id, request)
    except tickets.InvalidAssigneeError as error:
        raise HTTPException(422, "Assign the ticket to a support engineer or admin") from error
    if ticket is None:
        raise HTTPException(404, "Ticket not found")
    return ticket
