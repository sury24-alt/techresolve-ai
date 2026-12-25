# Architecture

## What the system does

An employee reports an IT problem in plain language. The system classifies it, searches the knowledge base, and then does one of three things: answers with cited steps, asks a follow-up question, or creates a ticket for a human. It should not guess when the evidence is weak.

## Status

| Part | State |
| --- | --- |
| FastAPI app, `/health`, Postgres with pgvector, CI | Built |
| Knowledge base (25 documents) | Built |
| Ingestion, chunking, embeddings, hybrid retrieval | Planned |
| LangGraph workflow with Groq | Planned |
| Tickets, JWT login, roles, audit log | Planned |
| React frontend | Planned |
| Evaluation and deployment | Planned |

## Target design

```mermaid
flowchart TD
    UI[React frontend] --> API[FastAPI]
    API --> Triage[Triage: category and priority]
    Triage --> Retrieval[Retrieval: hybrid search]
    Retrieval --> DB[(Postgres + pgvector)]
    Retrieval --> Diagnostic[Diagnostic: draft steps with citations]
    Diagnostic --> Verification{Verification: grounded and safe?}
    Verification -->|yes| Answer[Answer with citations]
    Verification -->|needs more information| FollowUp[Follow-up question]
    Verification -->|weak evidence or must escalate| Escalation[Create ticket for a human]
```

## Design decisions

**One Postgres database for everything.** pgvector stores embeddings next to users and tickets, so there is no separate vector database to run. Postgres full-text search also covers the keyword half of hybrid search.

**Hybrid search.** Semantic search finds "internet is not coming" when the document says "connection fails". Keyword search finds exact codes such as `AADSTS50105`, which embeddings often miss.

**A controlled graph, not free-running agents.** Each LangGraph node has one job and the edges are explicit, so every decision can be tested and explained.

**Humans keep the dangerous actions.** The AI cannot reset passwords, unlock accounts, grant access or run commands. Escalation rules in the knowledge base say when a human must take over.

**Structured documents.** Every knowledge base file has the same front matter and sections, so ingestion can split by section and filter by category.

## Health check

`GET /health` returns 200 only when Postgres answers and the `vector` extension is installed. Otherwise it returns 503, so a hosting platform can detect the failure. Error details go to the log and not to the caller.
