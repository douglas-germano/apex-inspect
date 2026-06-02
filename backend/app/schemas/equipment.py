from __future__ import annotations

from datetime import date, datetime

from app.models.enums import EquipmentStatus, EquipmentType
from app.schemas.common import ORMModel


class EquipmentBase(ORMModel):
    company_id: int
    type: EquipmentType
    name: str
    manufacturer: str | None = None
    model: str | None = None
    serial_number: str | None = None
    asset_tag: str | None = None
    location: str | None = None
    capacity: str | None = None
    manufacture_year: int | None = None
    applicable_standard: str | None = None
    inspection_periodicity_months: int = 12
    last_inspection_date: date | None = None
    next_inspection_date: date | None = None
    status: EquipmentStatus = EquipmentStatus.regular


class EquipmentCreate(EquipmentBase):
    pass


class EquipmentUpdate(ORMModel):
    company_id: int | None = None
    type: EquipmentType | None = None
    name: str | None = None
    manufacturer: str | None = None
    model: str | None = None
    serial_number: str | None = None
    asset_tag: str | None = None
    location: str | None = None
    capacity: str | None = None
    manufacture_year: int | None = None
    applicable_standard: str | None = None
    inspection_periodicity_months: int | None = None
    last_inspection_date: date | None = None
    next_inspection_date: date | None = None
    status: EquipmentStatus | None = None


class EquipmentRead(EquipmentBase):
    id: int
    company_name: str | None = None
    created_at: datetime
