from __future__ import annotations

from pydantic import BaseModel


class StatusCount(BaseModel):
    status: str
    total: int


class UpcomingDue(BaseModel):
    equipment_id: int
    equipment_name: str
    company_name: str
    next_inspection_date: str | None
    status: str


class DashboardRead(BaseModel):
    total_companies: int
    total_equipment: int
    overdue_inspections: int
    due_next_30_days: int
    reports_issued_this_month: int
    equipment_status: list[StatusCount]
    upcoming_due: list[UpcomingDue]
