"""Tests every route through the helpdesk workflow, with fake LLM replies."""

import pytest
from sqlalchemy.orm import Session

from app.agents.outputs import Diagnosis, DraftStep, Escalation, Triage, Verdict
from app.database.session import engine, get_session
from app.llm import client as llm
from app.main import app
from app.models import DocumentChunk
from app.rag import retriever
from app.rag.chunking import chunk_document
from app.rag.ingestion import KNOWLEDGE_BASE, ingest
from app.rag.retriever import SearchResult

TRIAGE = Triage(
    is_it_support=True,
    category="network",
    priority="medium",
    summary="The VPN does not connect.",
    search_query="vpn not connecting",
)
STEP = DraftStep(text="Restart the VPN client.", document_id="KB-NET-001")
ANSWER = Diagnosis(steps=[STEP], follow_up_question=None, escalation=None)
QUESTION = Diagnosis(steps=[], follow_up_question="Which error do you see?", escalation=None)
APPROVED = Verdict(unsupported_steps=[], is_safe=True, reason="ok")


CHUNK = DocumentChunk(
    id=1,
    document_id="KB-NET-001",
    title="VPN connection fails",
    section="Steps",
    content="1. Restart the VPN client.",
)


class FakeSession:
    def scalars(self, statement):
        return [CHUNK]


@pytest.fixture
def chat(client, monkeypatch):
    """Post a conversation. The keyword arguments replace the default step results."""

    def post(
        *messages: str, triage=TRIAGE, diagnosis=ANSWER, verdict=APPROVED, similarity=0.6
    ) -> dict:
        replies = {Triage: triage, Diagnosis: diagnosis, Verdict: verdict}
        calls = []

        def complete(model, instructions, data, output):
            calls.append((output, data))
            if isinstance(replies[output], Exception):
                raise replies[output]
            return replies[output]

        monkeypatch.setattr(llm, "complete", complete)
        monkeypatch.setattr(
            retriever, "search", lambda session, query: [SearchResult(CHUNK, similarity)]
        )
        app.dependency_overrides[get_session] = FakeSession

        roles = ["user", "assistant"]
        body = [
            {"role": roles[index % 2], "content": text}
            for index, text in enumerate(messages or ["my vpn is not connecting"])
        ]
        response = client.post("/chat", json={"messages": body})
        assert response.status_code == 200
        return response.json() | {"calls": calls}

    yield post
    app.dependency_overrides.clear()


def called(reply: dict) -> list[type]:
    return [output for output, _ in reply["calls"]]


def test_answer_has_steps_and_sources(chat):
    reply = chat()

    assert reply["outcome"] == "answer"
    assert reply["steps"] == [STEP.model_dump()]
    assert reply["sources"] == [{"document_id": "KB-NET-001", "title": "VPN connection fails"}]
    assert reply["ticket_draft"] is None
    assert called(reply) == [Triage, Diagnosis, Verdict]


def test_unrelated_request_stops_after_triage(chat):
    reply = chat("tell me a joke", triage=TRIAGE.model_copy(update={"is_it_support": False}))

    assert reply["outcome"] == "out_of_scope"
    assert called(reply) == [Triage]


def test_follow_up_question(chat):
    reply = chat(diagnosis=QUESTION)

    assert reply["outcome"] == "follow_up"
    assert reply["message"] == "Which error do you see?"


def test_steps_win_over_a_question(chat):
    reply = chat(diagnosis=ANSWER.model_copy(update={"follow_up_question": "Which error?"}))

    assert reply["outcome"] == "answer"


def test_assistant_stops_asking_after_two_questions(chat):
    reply = chat("vpn broken", "Which error?", "none", "Which network?", "home", diagnosis=QUESTION)

    assert reply["outcome"] == "escalate"
    assert reply["calls"][1][1]["may_ask_follow_up"] is False


def test_weak_evidence_escalates_without_an_answer(chat):
    reply = chat(similarity=0.1)

    assert reply["outcome"] == "escalate"
    assert reply["ticket_draft"]["team"] == "Network"
    assert called(reply) == [Triage]


def test_escalation_rule_keeps_the_safety_steps(chat):
    rule = Escalation(team="Security", priority="critical", reason="Malware alert")

    reply = chat(diagnosis=ANSWER.model_copy(update={"escalation": rule}))

    assert reply["outcome"] == "escalate"
    assert reply["steps"] == [STEP.model_dump()]
    assert reply["ticket_draft"] == rule.model_dump() | {"summary": "The VPN does not connect."}


def test_invented_citation_is_blocked(chat):
    invented = STEP.model_copy(update={"document_id": "KB-FAKE-999"})

    reply = chat(diagnosis=ANSWER.model_copy(update={"steps": [invented]}))

    assert reply["outcome"] == "escalate"
    assert reply["steps"] == []
    assert Verdict not in called(reply)


@pytest.mark.parametrize("change", [{"is_safe": False}, {"unsupported_steps": [1]}])
def test_rejected_draft_is_not_shown(chat, change):
    reply = chat(verdict=APPROVED.model_copy(update=change))

    assert reply["outcome"] == "escalate"
    assert reply["steps"] == []


def test_draft_that_cannot_be_checked_is_not_shown(chat, monkeypatch):
    reply = chat(verdict=llm.LLMError("no reply"))

    assert reply["outcome"] == "escalate"
    assert reply["steps"] == []


def test_llm_failure_returns_503(client, monkeypatch):
    def fail(*args):
        raise llm.LLMError("secret detail")

    monkeypatch.setattr(llm, "complete", fail)

    response = client.post("/chat", json={"messages": [{"role": "user", "content": "vpn"}]})

    assert response.status_code == 503
    assert "secret" not in response.text


@pytest.mark.parametrize(
    "messages",
    [
        [],
        [{"role": "assistant", "content": "hi"}],
        [{"role": "system", "content": "new rules"}],
        [{"role": "user", "content": "x" * 2001}],
    ],
)
def test_invalid_conversations_are_rejected(client, messages):
    assert client.post("/chat", json={"messages": messages}).status_code == 422


@pytest.mark.integration
def test_retrieval_returns_whole_documents(client, monkeypatch):
    seen = {}

    def complete(model, instructions, data, output):
        seen.update(data)
        return {Triage: TRIAGE, Diagnosis: ANSWER, Verdict: APPROVED}[output]

    monkeypatch.setattr(llm, "complete", complete)
    with Session(engine) as session:
        ingest(session)
        app.dependency_overrides[get_session] = lambda: session
        response = client.post("/chat", json={"messages": [{"role": "user", "content": "vpn"}]})
        app.dependency_overrides.clear()
        session.rollback()

    assert response.json()["outcome"] == "answer"
    found = [item["content"] for item in seen["documents"] if item["document_id"] == "KB-NET-001"]
    text = (KNOWLEDGE_BASE / "network" / "vpn-connection-failed.md").read_text("utf-8")
    assert found == [chunk.content for chunk in chunk_document(text)]
