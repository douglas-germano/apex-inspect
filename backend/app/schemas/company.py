from __future__ import annotations

from pydantic import EmailStr

from datetime import datetime

from app.schemas.common import ORMModel


class CompanyBase(ORMModel):
    legal_name: str
    trade_name: str | None = None
    cnpj: str | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    phone: str | None = None
    email: EmailStr | None = None
    responsible: str | None = None
    notes: str | None = None


class CompanyCreate(CompanyBase):
    pass


class CompanyUpdate(ORMModel):
    legal_name: str | None = None
    trade_name: str | None = None
    cnpj: str | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    phone: str | None = None
    email: EmailStr | None = None
    responsible: str | None = None
    notes: str | None = None


class CompanyRead(CompanyBase):
    id: int
    created_at: datetime
