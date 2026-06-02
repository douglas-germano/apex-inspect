from __future__ import annotations

from datetime import date, timedelta

from dateutil.relativedelta import relativedelta

from app.models.enums import EquipmentStatus


def calculate_next_inspection(last_date: date | None, periodicity_months: int) -> date:
    base_date = last_date or date.today()
    return base_date + relativedelta(months=periodicity_months)


def calculate_equipment_status(next_date: date | None, current_status: EquipmentStatus | None = None) -> EquipmentStatus:
    if current_status == EquipmentStatus.interditado:
        return EquipmentStatus.interditado
    if not next_date:
        return EquipmentStatus.regular
    today = date.today()
    if next_date < today:
        return EquipmentStatus.vencido
    if next_date <= today + timedelta(days=30):
        return EquipmentStatus.vencendo
    return EquipmentStatus.regular
