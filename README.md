# TechResolve AI

An agentic RAG IT helpdesk. An employee describes a problem, and the system finds the solution in the company's IT documents, answers with source citations, and escalates to a human when the evidence is weak.

**Status:** in development. The API skeleton, database and knowledge base are ready. See [the architecture](docs/ARCHITECTURE.md) for the design and progress.

**Stack:** FastAPI, PostgreSQL with pgvector, LangGraph, Groq, Sentence Transformers, React, TypeScript, Tailwind CSS, Docker, GitHub Actions.

## Run it locally

You need Git, Python 3.11 or newer, and Docker Desktop (running).

1. Get the code and create your settings file.

   ```bash
   git clone https://github.com/sury24-alt/techresolve-ai.git
   cd techresolve-ai
   cp .env.example .env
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

4. Start the API.

   ```bash
   uvicorn app.main:app --reload
   ```

5. Open <http://localhost:8000/health>. You should see `"status": "ok"`. The interactive API docs are at <http://localhost:8000/docs>.

The Groq key and JWT secret in `.env` can stay empty for now.

## Run the tests

From `backend/`, with the virtual environment active and the database running:

```bash
pytest
```

Use `pytest -m "not integration"` to skip the test that needs the database.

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
