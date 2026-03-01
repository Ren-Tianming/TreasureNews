from pydantic import BaseModel, Field


class UserRequest(BaseModel):
    username: str = Field(...,max_length=64)
    password: str = Field(min_length=8, max_length=64)