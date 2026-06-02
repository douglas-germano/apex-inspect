from __future__ import annotations

from datetime import date, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import extract, func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.company import Company
from app.models.equipment import Equipment
from app.models.enums import EquipmentStatus, UserRole
from app.models.inspection import Inspection
from app.models.report import Report
from app.models.user import User
from app.schemas.dashboard import DashboardRead, StatusCount, UpcomingDue
from app.services.equipment_service import calculate_equipment_status

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("", response_model=DashboardRead)
def dashboard(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    today = date.today()
    soon = today + timedelta(days=30)

    equipment_query = select(Equipment)
    company_filter = None
    if user.role == UserRole.cliente:
        company_filter = Equipment.company_id == user.company_id
        equipment_query = equipment_query.where(company_filter)

    equipment = list(db.scalars(equipment_query))
    for item in equipment:
        item.status = calculate_equipment_status(item.next_inspection_date, item.status)
    db.commit()

    company_count_query = select(func.count(Company.id))
    if user.role == UserRole.cliente:
        company_count_query = company_count_query.where(Company.id == user.company_id)

    reports_query = select(func.count(Report.id)).where(
        extract("month", Report.issued_at) == today.month,
        extract("year", Report.issued_at) == today.year,
    )
    if user.role == UserRole.cliente:
        reports_query = reports_query.join(Report.inspection).where(Inspection.company_id == user.company_id)

    status_counts = [
        StatusCount(status=status.value, total=sum(1 for item in equipment if item.status == status))
        for status in EquipmentStatus
    ]
    upcoming = sorted(
        [item for item in equipment if item.next_inspection_date and item.next_inspection_date <= soon],
        key=lambda item: item.next_inspection_date,
    )[:10]

    return DashboardRead(
        total_companies=db.scalar(company_count_query) or 0,
        total_equipment=len(equipment),
        overdue_inspections=sum(1 for item in equipment if item.next_inspection_date and item.next_inspection_date < today),
        due_next_30_days=sum(1 for item in equipment if item.next_inspection_date and today <= item.next_inspection_date <= soon),
        reports_issued_this_month=db.scalar(reports_query) or 0,
        equipment_status=status_counts,
        upcoming_due=[
            UpcomingDue(
                equipment_id=item.id,
                equipment_name=item.name,
                company_name=item.company.legal_name if item.company else "",
                next_inspection_date=item.next_inspection_date.isoformat() if item.next_inspection_date else None,
                status=item.status.value,
            )
            for item in upcoming
        ],
    )
