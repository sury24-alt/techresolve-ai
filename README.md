# TechResolve AI

An agentic RAG IT helpdesk. An employee describes a problem, and the system finds the solution in the company's IT documents, answers with source citations, and escalates to a human when the evidence is weak.

**Live app:** <https://frontend-six-theta-79.vercel.app>. It runs on free servers that sleep when nobody uses them, so the first visit can take a minute.

![A chat where the assistant answers a printer problem with seven steps and a link to the source document](docs/images/answer.png)

When a problem needs a human, the assistant opens a ticket and says what to do until then:

![A chat about a suspicious attachment, with four safety steps and a link to the new ticket](docs/images/escalation.png)

See [the architecture](docs/ARCHITECTURE.md) for the design, and [the deployment guide](docs/DEPLOYMENT.md) to put your own copy online.

## How it works

```mermaid
flowchart TD
    User([Employee]) --> Web[React web app<br>Vercel]
    Web -->|/api| API[FastAPI<br>Render]
    API --> DB[(Postgres + pgvector<br>Neon)]

    subgraph Graph[LangGraph workflow]
        Triage[Triage<br>LLM] --> Retrieval[Retrieval<br>hybrid search + reranking]
        Retrieval --> Diagnostic[Diagnostic<br>LLM drafts cited steps]
        Diagnostic --> Verification[Verification<br>LLM checks the draft]
    end

    API --> Triage
    Retrieval <--> DB
    Triage -->|not about IT| Refusal[Polite refusal]
    Verification -->|supported and safe| Answer[Steps with sources]
    Verification -->|too vague| Question[Follow-up question]
    Verification -->|weak evidence, risk,<br>or an escalation rule| Ticket[Ticket for a human]
```

The LLM runs on Groq. A small model does the triage, and a larger one writes and checks the answer. A draft that fails the check is never shown.

**Stack:** FastAPI, PostgreSQL with pgvector, LangGraph, Groq, ONNX Runtime, React, TypeScript, Tailwind CSS, Docker, GitHub Actions.

## Run it locally

You need Git, Python 3.11 or newer, Node.js 22.12 or newer, and Docker Desktop (running).

1. Get the code and create your settings file.

   ```bash
   git clone https://github.com/sury24-alt/techresolve-ai.git
   cd techresolve-ai
   cp .env.example .env
   ```

   Open `.env` and set `JWT_SECRET` to a random value. The app does not start without it. To generate one, run:

   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(48))"
   ```

2. Start the database.

   ```bash
   docker compose up -d --wait
   ```

3. Create a virtual environment and install the packages.

   ```bash
   cd backend
   python -m venv .venv
   source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
   pip install -r requirements-dev.txt
   ```

4. Create the tables and load the knowledge base. The first run downloads the embedding model (about 23 MB).

   ```bash
   alembic upgrade head
   python -m app.rag.ingestion
   ```

5. Start the API.

   ```bash
   uvicorn app.main:app --reload
   ```

6. Open <http://localhost:8000/health>. You should see `"status": "ok"`. The interactive API docs are at <http://localhost:8000/docs>.

7. Start the web app in a second terminal, and open <http://localhost:5173>.

   ```bash
   cd frontend
   npm install
   npm run dev
   ```

The chat needs a free Groq API key. See [Try the assistant](#try-the-assistant).

## Create accounts

1. Select **Create an account** in the web app. New accounts have the `employee` role.
2. To make yourself an admin, run this from `backend/`, and reload the web app. After that, you can change other people's roles on the **People** page.

   ```bash
   python -m app.set_role you@example.com admin
   ```

| Role | Can do |
| --- | --- |
| `employee` | Chat, and see their own conversations and tickets |
| `support` | Also see every ticket, and change its status, team, priority and assignee |
| `admin` | Also list users and change their roles |

To use the API without the web app, open <http://localhost:8000/docs>, select **Authorize**, and enter your email as the username and your password.

## Try the search

Open <http://localhost:8000/docs>, choose `POST /search`, select **Try it out**, and send:

```json
{ "query": "my vpn is not connecting from home" }
```

Each result has the document `id` to cite, the matching text, and a `similarity` that shows how strong the match is. The first search is slow, because it downloads and loads the reranking model (about 23 MB). Run `python -m app.rag.ingestion` again whenever you change a document.

## Try the assistant

Create a free API key at <https://console.groq.com>, set `GROQ_API_KEY` in `.env`, and restart the API. Then ask something in the web app, or send this to `POST /chat`:

```json
{ "message": "my vpn is not connecting from home" }
```

The `outcome` is one of:

- `answer`: steps, each with the id of the document it comes from.
- `follow_up`: a question. Send your reply with the `conversation_id` from the response.
- `escalate`: a human must take over, so a ticket was opened. `ticket_id` is its number in `GET /tickets/{ticket_id}`. The reply sometimes has steps to take right now.
- `out_of_scope`: the request is not about IT.

The free Groq plan is rate limited. If it is exhausted, or the key is missing, `/chat` returns 503. Each person can send 6 messages a minute and 25 a day.

## Run the tests

From `backend/`, with the virtual environment active the database running and the tables created:

```bash
pytest
```

For the web app, run `npm test` from `frontend/`.

Use `pytest -m "not integration"` to skip the tests that need the database and the embedding model.

## Search quality

On 50 test questions, the right document is in the top five results 98% of the time (Recall@5) and first 92% of the time (Hit@1). See [the evaluation](evaluation/README.md) for the method, a comparison of search methods and the limits of these numbers. The questions were written by the author of the documents, so expect lower numbers in real use.

## Answer quality

**Faithfulness:** a model from another company compared 150 steps in 24 answers with the documents they cite, and 141 of them (94%) were supported. It also caught all 24 false steps that were added to test it.

**Outcomes:** The latest version handled all 17 test conversations correctly with the real LLM, in one run on 26 December 2026. The prompts were improved with the same conversations, so expect a lower rate in real use. See [the evaluation](evaluation/README.md#answers) for both.

## Common problems

- **Port 5432 is already in use:** another Postgres is running. Set `POSTGRES_PORT=5433` in `.env`, change the port in `DATABASE_URL` to 5433, and run `docker compose up -d --wait` again.
- **`/health` returns 503:** the database is not reachable. Check `docker compose ps`, and look at the API terminal for the exact error.
- **`"database": "connected"` but `"pgvector": null`:** the volume was created without the extension. Run `docker compose exec db psql -U techresolve -c "CREATE EXTENSION IF NOT EXISTS vector;"`.

## Folders

| Folder | Contents |
| --- | --- |
| `backend/app` | The API, agents, RAG pipeline and database code |
| `backend/tests` | Pytest tests |
| `knowledge_base` | The IT support documents that the assistant answers from |
| `evaluation` | Test questions and accuracy measurements |
| `frontend` | The React app |
| `docs` | Architecture and design decisions |
