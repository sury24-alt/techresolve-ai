from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field

Role = Literal["employee", "support", "admin"]
Email = Annotated[EmailStr, AfterValidator(str.lower)]


class Registration(BaseModel):
    email: Email
    password: str = Field(min_length=12, max_length=128)


class UserView(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: Role


class RoleChange(BaseModel):
    role: Role


class Token(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
