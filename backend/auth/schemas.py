from typing import Literal

from pydantic import BaseModel, Field

UserType = Literal["admin", "user"]


class RegisterRequest(BaseModel):
    user_id: str = Field(min_length=1)
    password: str = Field(min_length=8)
    user_type: Literal["user","admin"]="user"

class LoginRequest(BaseModel):
    user_id: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    user_id: str
    user_type: UserType
