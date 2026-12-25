# Architecture

## What the system does

An employee reports an IT problem in plain language. The system classifies it, searches the knowledge base, and then does one of three things: answers with cited steps, asks a follow-up question, or creates a ticket for a human. It should not guess when the evidence is weak.

## Status

| Part | State |
| --- | --- |
| FastAPI app, `/health`, Postgres with pgvector, CI | Built |
| Knowledge base (25 documents) | Built |
| Ingestion, chunking, embeddings, hybrid search, `POST /search` | Built |
| Reranking and the 50-question search evaluation | Built |
| LangGraph workflow with Groq | Planned |
| Tickets, JWT login, roles, audit log | Planned |
| React frontend | Planned |
| Answer evaluation and deployment | Planned |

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

## Retrieval pipeline

**Ingestion** (`python -m app.rag.ingestion`) runs when documents change:

1. Read each document's front matter and split the body by section. Sections over 110 words are split between list items, because the embedding model ignores text after 256 tokens.
2. Turn each chunk, together with its title, into a vector of 384 numbers with `all-MiniLM-L6-v2`.
3. Replace all rows in `document_chunks` in one transaction, so a failed run keeps the old data.

**Search** (`app/rag/retriever.py`) runs for each question:

1. Semantic search takes the 20 chunks whose vectors are closest to the question.
2. Keyword search takes the 20 best full-text matches. Titles and tags count more than body text.
3. Reciprocal rank fusion adds `1 / (60 + rank)` from each list. It uses ranks because the two kinds of score cannot be compared directly.

4. A cross-encoder, `ms-marco-MiniLM-L6-v2`, reads the question together with each of the best 20 chunks and reorders them. This is the slowest step. [The evaluation](../evaluation/README.md) shows what it gains.

Each result also carries its cosine similarity. The reranking score only orders results, so the similarity is what later steps can use to detect weak evidence.

There is no vector index yet. With about 100 chunks an exact scan is fast and never misses a match.

## Design decisions

**One Postgres database for everything.** pgvector stores embeddings next to users and tickets, so there is no separate vector database to run. Postgres full-text search also covers the keyword half of hybrid search.

**Hybrid search.** Semantic search finds "internet is not coming" when the document says "connection fails". Keyword search finds exact codes such as `AADSTS50105`, which embeddings often miss.

**A controlled graph, not free-running agents.** Each LangGraph node has one job and the edges are explicit, so every decision can be tested and explained.

**Humans keep the dangerous actions.** The AI cannot reset passwords, unlock accounts, grant access or run commands. Escalation rules in the knowledge base say when a human must take over.

**Structured documents.** Every knowledge base file has the same front matter and sections, so ingestion can split by section and filter by category.

## Health check

`GET /health` returns 200 only when Postgres answers and the `vector` extension is installed. Otherwise it returns 503, so a hosting platform can detect the failure. Error details go to the log and not to the caller.
