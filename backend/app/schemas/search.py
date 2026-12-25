from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints

Category = Literal["network", "email", "security", "account", "hardware", "software"]


class SearchRequest(BaseModel):
    # The pattern rejects NUL characters, which Postgres cannot store or compare.
    query: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True, min_length=1, max_length=500, pattern=r"^[^\x00]*$"
        ),
    ]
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
