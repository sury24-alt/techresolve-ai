"""FastAPI entry point. Run from backend/ with: uvicorn app.main:app --reload"""

from fastapi import FastAPI

from app.api import auth, chat, documents, health, search, tickets, users

app = FastAPI(title="TechResolve AI", version="0.1.0")
app.include_router(health.router)
app.include_router(search.router)
app.include_router(documents.router)
app.include_router(chat.router)
app.include_router(auth.router)
app.include_router(tickets.router)
app.include_router(users.router)
