from __future__ import annotations

from pydantic import EmailStr

from app.models.enums import UserRole
from app.schemas.common import ORMModel
from datetime import datetime


class UserBase(ORMModel):
    name: str
    email: EmailStr
    role: UserRole
    company_id: int | None = None
    is_active: bool = True


class UserCreate(UserBase):
    password: str


class UserUpdate(ORMModel):
    name: str | None = None
    email: EmailStr | None = None
    role: UserRole | None = None
    company_id: int | None = None
    is_active: bool | None = None
    password: str | None = None


class UserRead(UserBase):
    id: int
    created_at: datetime
    consent_given_at: datetime | None = None
    privacy_policy_version: str | None = None
    anonymized_at: datetime | None = None
