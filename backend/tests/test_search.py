"""Search tests against a real database and the real embedding model."""

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.database.session import engine, get_session
from app.main import app
from app.models import DocumentChunk, User
from app.rag.ingestion import ingest


@pytest.fixture(scope="module")
def session():
    """A session with the knowledge base loaded. Everything is rolled back at the end."""
    with Session(engine) as session:
        ingest(session)
        yield session
        session.rollback()


@pytest.fixture
def search(client, session):
    app.dependency_overrides[get_session] = lambda: session
    app.dependency_overrides[get_current_user] = lambda: User(id=1, role="employee")
    yield lambda **body: client.post("/search", json=body)
    app.dependency_overrides.clear()


@pytest.mark.integration
@pytest.mark.parametrize(
    ("query", "document_id"),
    [
        ("my vpn is not connecting from home", "KB-NET-001"),
        ("I got a weird email asking for my password", "KB-SEC-001"),
        ("someone stole my laptop bag", "KB-SEC-003"),
        ("second screen stays black", "KB-HRD-003"),
        ("excel closes by itself", "KB-SFT-003"),
        ("AADSTS50105", "KB-ACC-004"),
        ("error 0x80070005 when installing", "KB-SFT-001"),
    ],
)
def test_finds_the_right_document(search, query, document_id):
    response = search(query=query)

    assert response.status_code == 200
    assert response.json()[0]["document_id"] == document_id


@pytest.mark.integration
def test_category_filter_and_limit(search):
    hits = search(query="password", category="email", limit=3).json()

    assert len(hits) == 3
    assert {hit["category"] for hit in hits} == {"email"}


@pytest.mark.integration
def test_unrelated_question_has_low_similarity(search):
    related = search(query="printer says offline", limit=1).json()[0]
    unrelated = search(query="what is the cafeteria menu today", limit=1).json()[0]

    assert unrelated["similarity"] < 0.2 < related["similarity"]


@pytest.mark.integration
@pytest.mark.parametrize("query", ["'; DROP TABLE document_chunks; --", "a & | ! :* (", "!!!"])
def test_special_characters_are_safe(search, query):
    assert search(query=query).status_code == 200


@pytest.mark.integration
def test_cited_document_can_be_opened(client, search):
    document = client.get("/documents/KB-NET-001").json()

    assert document["title"] == "VPN connection fails or keeps dropping"
    assert [section["heading"] for section in document["sections"]] == [
        "Symptoms",
        "Steps",
        "Escalation rule",
    ]
    assert document["sections"][1]["content"].count("\n") == 6
    assert client.get("/documents/KB-NOPE").status_code == 404


@pytest.mark.integration
def test_ingesting_again_does_not_duplicate(session):
    count = ingest(session)

    assert session.scalar(select(func.count()).select_from(DocumentChunk)) == count


@pytest.mark.parametrize(
    "body",
    [
        {"query": "   "},
        {"query": "a\x00b"},
        {"query": "x" * 501},
        {"query": "vpn", "category": "cooking"},
        {"query": "vpn", "limit": 0},
    ],
)
def test_invalid_requests_are_rejected(client, body):
    app.dependency_overrides[get_current_user] = lambda: User(id=1, role="employee")
    response = client.post("/search", json=body)
    app.dependency_overrides.clear()

    assert response.status_code == 422
