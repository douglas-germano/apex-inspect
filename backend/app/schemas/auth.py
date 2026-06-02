from __future__ import annotations

from pydantic import BaseModel, EmailStr

from app.models.enums import UserRole
from app.schemas.common import ORMModel


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "CurrentUser"


class CurrentUser(ORMModel):
    id: int
    name: str
    email: EmailStr
    role: UserRole
    company_id: int | None = None


TokenResponse.model_rebuild()
