"""Field types shared by several requests."""

from typing import Annotated

from pydantic import Field, StringConstraints

# A database id. Larger numbers do not fit in the column and would cause a database error.
Id = Annotated[int, Field(ge=1, le=2**31 - 1)]

# Text typed by a user. The pattern rejects NUL characters, which Postgres cannot store.
Text = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=2000, pattern=r"^[^\x00]*$"),
]
