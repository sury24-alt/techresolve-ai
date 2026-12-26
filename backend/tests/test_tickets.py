"""Conversations, tickets and permissions, with a real database and a fake AI workflow."""

import pytest

from app.config import settings
from app.llm.client import LLMError
from app.models import User
from app.schemas.chat import AssistantReply, Source, Step, TicketDraft
from app.security.tokens import create_token
from app.workflows import graph

pytestmark = pytest.mark.integration

ANSWER = AssistantReply(
    outcome="answer",
    message="Try these steps:",
    steps=[Step(text="Restart the laptop.", document_id="KB-HRD-001")],
    sources=[Source(document_id="KB-HRD-001", title="Laptop is running slowly")],
)


def escalation(team="Hardware", priority="medium") -> AssistantReply:
    draft = TicketDraft(team=team, priority=priority, summary="Slow laptop", reason="Steps failed")
    return AssistantReply(outcome="escalate", message="This needs a human.", ticket_draft=draft)


class Person:
    def __init__(self, client, db, role: str, name: str):
        user = User(email=f"{name}@corp.com", password_hash="unused", role=role)
        db.add(user)
        db.commit()
        self.id = user.id
        self.client = client
        self.headers = {"Authorization": f"Bearer {create_token(user.id)}"}

    def request(self, method: str, path: str, expect: int = 200, **json):
        body = {"json": json} if json else {}
        response = self.client.request(method, path, headers=self.headers, **body)
        assert response.status_code == expect, response.text
        return response.json() if response.content else None


@pytest.fixture
def ana(client, db):
    return Person(client, db, "employee", "ana")


@pytest.fixture
def bob(client, db):
    return Person(client, db, "employee", "bob")


@pytest.fixture
def support(client, db):
    return Person(client, db, "support", "sam")


@pytest.fixture
def admin(client, db):
    return Person(client, db, "admin", "ada")


@pytest.fixture
def ai(monkeypatch):
    """Set what the AI replies. Returns the conversations that the AI received."""
    seen = []

    def set_reply(reply: AssistantReply | Exception) -> list:
        def run(session, messages):
            seen.append([(message.role, message.content) for message in messages])
            if isinstance(reply, Exception):
                raise reply
            return reply

        monkeypatch.setattr(graph, "run", run)
        return seen

    return set_reply


@pytest.fixture
def ticket_id(ai, ana) -> int:
    ai(escalation())
    return ana.request("POST", "/chat", message="slow laptop")["ticket_id"]


def test_conversation_is_saved_and_sent_to_the_ai(ai, ana):
    seen = ai(ANSWER)
    first = ana.request("POST", "/chat", message="slow laptop")
    ana.request("POST", "/chat", message="still slow", conversation_id=first["conversation_id"])

    assert first["ticket_id"] is None
    assert seen[1] == [
        ("user", "slow laptop"),
        ("assistant", "Try these steps:\n1. Restart the laptop."),
        ("user", "still slow"),
    ]
    saved = ana.request("GET", f"/conversations/{first['conversation_id']}")
    assert [message["role"] for message in saved["messages"]] == ["user", "assistant"] * 2
    assert saved["messages"][1]["reply"]["sources"] == ANSWER.model_dump()["sources"]
    assert [item["title"] for item in ana.request("GET", "/conversations")] == ["slow laptop"]


def test_feedback_is_saved_only_for_your_own_ai_replies(ai, ana, bob):
    ai(ANSWER)
    reply = ana.request("POST", "/chat", message="slow laptop")
    path = f"/messages/{reply['message_id']}/feedback"

    bob.request("PUT", path, expect=404, helpful=False)
    ana.request("PUT", path, expect=204, helpful=True)

    saved = ana.request("GET", f"/conversations/{reply['conversation_id']}")["messages"]
    assert [message["helpful"] for message in saved] == [None, True]
    ana.request("PUT", f"/messages/{saved[0]['id']}/feedback", expect=404, helpful=True)


def test_chat_limits(ai, ana, bob, monkeypatch):
    ai(ANSWER)
    monkeypatch.setattr(settings, "chat_messages_per_day", 2)
    for _ in range(2):
        ana.request("POST", "/chat", message="slow laptop")
    assert "daily limit" in ana.request("POST", "/chat", expect=429, message="again")["detail"]

    monkeypatch.setattr(settings, "chat_messages_per_day", 100)
    for _ in range(6):
        bob.request("POST", "/chat", message="slow laptop")
    assert "Too many" in bob.request("POST", "/chat", expect=429, message="again")["detail"]


def test_nothing_is_saved_when_the_ai_fails(ai, ana):
    ai(LLMError("secret detail"))

    error = ana.request("POST", "/chat", expect=503, message="slow laptop")

    assert "secret" not in str(error)
    assert ana.request("GET", "/conversations") == []


def test_escalation_opens_one_ticket_per_conversation(ai, ana, ticket_id):
    ticket = ana.request("GET", f"/tickets/{ticket_id}")
    again = ana.request(
        "POST", "/chat", message="hello?", conversation_id=ticket["conversation_id"]
    )

    assert again["ticket_id"] == ticket_id
    path = f"/conversations/{ticket['conversation_id']}"
    assert ana.request("GET", path)["open_ticket_id"] == ticket_id
    assert len(ana.request("GET", "/tickets")) == 1
    assert ticket["status"] == "open"
    assert ticket["created_by"]["id"] == ana.id
    assert [(event["action"], event["actor"]) for event in ticket["events"]] == [("created", None)]


def test_more_serious_problem_moves_the_ticket_to_the_right_team(ai, ana, ticket_id):
    conversation_id = ana.request("GET", f"/tickets/{ticket_id}")["conversation_id"]
    ai(escalation("Security", "critical"))
    ana.request("POST", "/chat", message="files are encrypted", conversation_id=conversation_id)

    ticket = ana.request("GET", f"/tickets/{ticket_id}")

    assert (ticket["team"], ticket["priority"]) == ("Security", "critical")
    assert ticket["events"][-1]["changes"] == {
        "team": ["Hardware", "Security"],
        "priority": ["medium", "critical"],
    }


def test_new_problem_after_resolution_opens_a_new_ticket(ai, ana, support, ticket_id):
    ticket = support.request("PATCH", f"/tickets/{ticket_id}", status="resolved")

    again = ana.request("POST", "/chat", message="again", conversation_id=ticket["conversation_id"])

    assert again["ticket_id"] not in (None, ticket_id)


def test_employees_cannot_reach_each_others_data(ana, bob, ticket_id):
    conversation_id = ana.request("GET", f"/tickets/{ticket_id}")["conversation_id"]

    assert bob.request("GET", "/tickets") == []
    assert bob.request("GET", "/conversations") == []
    bob.request("GET", f"/tickets/{ticket_id}", expect=404)
    bob.request("GET", f"/conversations/{conversation_id}", expect=404)
    bob.request("POST", "/chat", expect=404, message="hi", conversation_id=conversation_id)


def test_employees_cannot_use_support_or_admin_actions(ana, support, ticket_id):
    ana.request("PATCH", f"/tickets/{ticket_id}", expect=403, status="resolved")
    ana.request("GET", "/users", expect=403)
    ana.request("PATCH", f"/users/{ana.id}/role", expect=403, role="admin")
    support.request("PATCH", f"/users/{support.id}/role", expect=403, role="admin")


def test_support_handles_a_ticket_and_every_change_is_recorded(support, ana, ticket_id):
    assert [t["id"] for t in support.request("GET", "/tickets?status=open&team=Hardware")] == [
        ticket_id
    ]
    support.request(
        "PATCH",
        f"/tickets/{ticket_id}",
        status="in_progress",
        assigned_to_id=support.id,
        note="Checking the disk",
    )

    ticket = ana.request("GET", f"/tickets/{ticket_id}")

    assert ticket["status"] == "in_progress"
    assert ticket["assigned_to"]["id"] == support.id
    event = ticket["events"][-1]
    assert event["actor"]["id"] == support.id
    assert event["note"] == "Checking the disk"
    assert event["changes"] == {
        "status": ["open", "in_progress"],
        "assigned_to_id": [None, support.id],
    }
    assert support.request("GET", "/tickets?status=open") == []


def test_invalid_ticket_updates_are_rejected(ana, support, ticket_id):
    path = f"/tickets/{ticket_id}"
    support.request("PATCH", path, expect=422, assigned_to_id=ana.id)
    support.request("PATCH", path, expect=422, assigned_to_id=99_999_999_999)
    support.request("PATCH", path, expect=422, assigned_to_id=2_000_000_000)
    support.request("PATCH", path, expect=422, status=None)
    support.request("PATCH", path, expect=422, status="deleted")
    support.request("PATCH", "/tickets/99999999999", expect=422, status="resolved")


def test_admin_changes_roles_and_it_applies_at_once(admin, ana):
    ana.request("GET", "/users", expect=403)
    admin.request("PATCH", f"/users/{ana.id}/role", role="admin")

    assert {user["id"] for user in ana.request("GET", "/users")} >= {admin.id, ana.id}
    admin.request("PATCH", f"/users/{admin.id}/role", expect=409, role="employee")
