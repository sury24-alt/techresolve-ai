"""FastAPI entry point. Run from backend/ with: uvicorn app.main:app --reload"""

from fastapi import FastAPI

from app.api import health

app = FastAPI(title="TechResolve AI", version="0.1.0")
app.include_router(health.router)
