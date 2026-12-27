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
| LangGraph workflow with Groq, `POST /chat` | Built, tested with the real LLM |
| Login, roles, saved conversations, tickets, audit log | Built |
| Rate limiting | Built |
| React web app, feedback on answers | Built |
| Deployment on Neon, Render and Vercel | Live. See [the deployment guide](DEPLOYMENT.md) |
| Evaluation of answers and faithfulness | Built. See [the evaluation](../evaluation/README.md) |
| Masking of sensitive data | Planned |

## Workflow

```mermaid
flowchart TD
    UI[React frontend] --> API[FastAPI]
    API --> Login{Logged in?}
    Login --> Triage[Triage: category, priority, search query]
    Triage -->|not about IT| OutOfScope[Polite refusal]
    Triage --> Retrieval[Retrieval: hybrid search]
    Retrieval --> DB[(Postgres + pgvector)]
    Retrieval -->|nothing relevant| Escalation
    Retrieval --> Diagnostic[Diagnostic: draft steps with citations]
    Diagnostic --> Verification{Verification: grounded and safe?}
    Verification -->|yes| Answer[Answer with citations]
    Verification -->|needs more information| FollowUp[Follow-up question]
    Verification -->|not grounded, or a rule says escalate| Escalation[Ticket for a human]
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

4. A cross-encoder, `ms-marco-MiniLM-L6-v2`, reads the question together with each of the best 10 combined chunks and reorders them. This is the slowest step. [The evaluation](../evaluation/README.md) shows what it gains.

Each result also carries its cosine similarity. The reranking score only orders results, so the similarity is what later steps can use to detect weak evidence.

Both models run as 8-bit ONNX files with ONNX Runtime. PyTorch alone would use more memory than the free server has.

There is no vector index yet. With about 100 chunks an exact scan is fast and never misses a match.

## Answer workflow

`app/workflows/graph.py` connects the steps, and each step is one file in `app/agents`:

1. **Triage** (LLM) decides whether this is an IT problem, sets category and priority, and turns the conversation into one search query.
2. **Retrieval** (no LLM) searches for chunks, then loads the whole document of each one, so that no safety step or escalation rule is missing. If nothing is similar enough, it goes straight to escalation.
3. **Diagnostic** (LLM) drafts steps with a document id each, or a follow-up question, or an escalation. It may ask at most two follow-up questions per conversation.
4. **Verification** first checks in code that every cited document was really retrieved. Then a second LLM call checks that the documents support each step and that the draft is safe.
5. **Escalation** (no LLM) prepares a ticket. A draft that failed verification is never shown.

The LLM replies in a fixed JSON schema, so the code never has to parse free text. Conversations and documents are sent as JSON data, apart from the instructions, to make prompt injection harder. The LLM has no tools, so a successful injection still cannot change anything.

Each question uses three LLM calls: a small model does the triage, and a larger one writes and checks the answer. If Groq fails, `/chat` returns 503. If only the check fails, the draft is hidden and a human takes over.

The API saves each conversation, so the client sends only the new message. The AI sees the last 10 messages, including the steps it already gave.

## Accounts and permissions

**Passwords** are stored as Argon2 hashes. Login takes equally long for a wrong password and an unknown email, so it does not reveal who has an account.

**Tokens** are JWTs, signed with `JWT_SECRET` and valid for eight hours. A token holds only the user id. The role is read from the database on each request, so a role change works immediately.

**Roles** are `employee`, `support` and `admin`. Anyone can register, but only as an employee. Someone else's ticket or conversation gives 404, the same as one that does not exist.

**Limits** stop password guessing and protect the small Groq quota:

| Action | Limit |
| --- | --- |
| Failed logins | 10 per account in 15 minutes |
| New accounts | 20 per hour in total |
| Chat messages | 6 a minute and 25 a day per person |

The daily limit is counted in the database. The others are kept in memory, which works because one API process runs. With several processes they would move to a shared store such as Redis.

## Tickets

When the workflow escalates, the API opens a ticket automatically, because a person with a malware infection may not come back to confirm it. A conversation has at most one ticket that is not resolved. If the problem turns out to be more serious, that ticket moves to the new team and priority.

Every change adds a row to `ticket_events` with the person, the old and new values, and an optional note. An empty person means that the AI made the change.

## Web app

`frontend/` is a React app. Employees chat, open cited documents, say whether an answer helped, and follow their tickets. Support works on all tickets, and admins manage roles.

- All API calls go through `src/services/api.ts`, which adds the login token. If the API rejects the token, the app returns to the login page.
- The app calls `/api/...` on its own address, and the server that hosts it forwards the calls to FastAPI. The browser sees one site, so no CORS settings are needed.
- The token is in `localStorage`, so a script injected into the page could read it. React escapes all text, and the app never inserts raw HTML, which is the main protection against that.
- Hidden buttons are only for convenience. The API checks every permission itself.

## Design decisions

**One Postgres database for everything.** pgvector stores embeddings next to users and tickets, so there is no separate vector database to run. Postgres full-text search also covers the keyword half of hybrid search.

**Hybrid search.** Semantic search finds "internet is not coming" when the document says "connection fails". Keyword search finds exact codes such as `AADSTS50105`, which embeddings often miss.

**A controlled graph, not free-running agents.** Each LangGraph node has one job and the edges are explicit, so every decision can be tested and explained.

**Humans keep the dangerous actions.** The AI cannot reset passwords, unlock accounts, grant access or run commands. Escalation rules in the knowledge base say when a human must take over.

**Structured documents.** Every knowledge base file has the same front matter and sections, so ingestion can split by section and filter by category.

## Health checks

`GET /health` returns 200 only when Postgres answers and the `vector` extension is installed. Otherwise it returns 503, so a monitoring tool can detect the failure. Error details go to the log and not to the caller.

`GET /live` does not use the database. Render calls it every few seconds and restarts the API when it fails, and a restart would not fix a database problem. It also lets the free database go to sleep.
