from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints

from app.schemas.fields import Text

Category = Literal["network", "email", "security", "account", "hardware", "software"]


class SearchRequest(BaseModel):
    query: Annotated[Text, StringConstraints(max_length=500)]
    category: Category | None = None
    limit: int = Field(default=5, ge=1, le=20)


class SearchHit(BaseModel):
    document_id: str
    title: str
    category: str
    severity: str
    section: str
    content: str
    score: float
    similarity: float
